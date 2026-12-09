# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /unzip - all command & callback handlers (N1,N3,N4,N5,N7,N8)│
# ├─────────────────────────────────────────────────────────────┤
# │  Callback namespace: every /unzip callback_data starts with   │
# │  "uz_" or "dlroute_" (downloader hand-off) - a prefix never    │
# │  used anywhere else in either source project (see             │
# │  FEATURE_MATRIX.md section 4.3), so it can never collide with  │
# │  "roxybot_...", "^set", "^close", "^pdf", "^generate", "^#",   │
# │  "^aio", "^status" or any other existing handler.              │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import time
import shutil
import asyncio
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from tracer import logger
from core.nexus import dm, settings as bot_settings
from core.corestate import dataBASE
from core.i18n import getLang
from sentinel.workspace import work as workspace_mgr
from sentinel.ramguard import check_memory_for_file
from sentinel.cmdlist import get_non_command_filter

from archive.engine import engine as archive_engine
from archive.unzip.strings import uz
from archive.unzip.detect import (
    ArchiveKind, detect_archive_kind, detect_multipart, looks_like_archive_name, display_name,
)
from archive.unzip.safety import (
    ToolMissingError, PasswordRequiredError, WrongPasswordError, CorruptArchiveError,
    ExtractionLimitError, limits,
)
from archive.unzip.engine import unzip_engine
from archive.unzip.state import (
    UnzipSession, get_session, get_or_create_session, reset_session,
)
from archive.unzip.tree import build_tree_summary, render_tree_text, filter_entries, sort_entries, classify_extension
from archive.unzip.delivery import deliver_files, _extract_sent_file_ref
from archive.unzip import passwords

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

DOWNLOAD_PATH = "downloads"


def _create_progress_bar(current: int, total: int, width: int = 10) -> str:
    pct = (current / total) * 100 if total else 0
    filled = int(width * current // total) if total else 0
    bar = "\u2612" * filled + "\u2610" * (width - filled)
    return f"[{bar}] {pct:.1f}%"


async def _lang(session_or_chat_id) -> str:
    chat_id = session_or_chat_id.chat_id if isinstance(session_or_chat_id, UnzipSession) else session_or_chat_id
    try:
        return await getLang(chat_id)
    except Exception:
        return "eng"


# ======================================================================
# Cleanup / cancel (rule N6, N8) - exported for the unified /cancel
# handler in user/help_stats.py to call.
# ======================================================================
async def cancel_unzip_session(user_id: int) -> bool:
    """Called from the unified /cancel handler (rule N8). Returns True if
    there was anything to cancel."""
    session = get_session(user_id)
    if not session:
        return False
    session.cancelled = True
    _cleanup_workspace(session)
    reset_session(user_id)
    return True


def _cleanup_workspace(session: UnzipSession) -> None:
    """Guaranteed workspace cleanup on success / error / cancel (rule N6)."""
    try:
        if session.workdir and os.path.exists(session.workdir):
            shutil.rmtree(session.workdir, ignore_errors=True)
    except Exception as e:
        logger.warning(f"Could not clean up /unzip workspace for user {session.user_id}: {e}")


async def _send_tool_missing(message: Message, kind: str, error: Exception) -> None:
    lang = await _lang(message.chat.id)
    await message.reply_text(uz("TOOL_MISSING", lang, display_name(kind), str(error)))


# ======================================================================
# N1 - entry points
# ======================================================================
@RoxyBot.on_message(filters.command("unzip") & filters.private)
async def unzip_command(client: RoxyBot, message: Message):
    """/unzip - entry point. Also handles "reply to any archive with /unzip" (rule N1)."""
    user_id = message.from_user.id
    lang = await _lang(message.chat.id)

    if message.reply_to_message and _reply_looks_like_archive(message.reply_to_message):
        await start_unzip_from_message(client, message.reply_to_message)
        return

    session = get_or_create_session(user_id, message.chat.id)
    if session.stage == "extracting":
        await message.reply_text("\u23F3 An extraction is already running - use the Pause/Cancel buttons on that message, or send another archive to queue it.")
        return

    session.stage = "awaiting_archive"
    await message.reply_text(uz("ASK_ARCHIVE", lang))


def _reply_looks_like_archive(reply_msg: Message) -> bool:
    doc = reply_msg.document or reply_msg.video or reply_msg.audio
    if not doc:
        return False
    name = getattr(doc, "file_name", None) or ""
    return looks_like_archive_name(name) if name else False


def _incoming_filename(message: Message) -> str:
    if message.document:
        return message.document.file_name or ""
    if message.video:
        return message.video.file_name or f"video_{message.video.file_unique_id}.mp4"
    if message.audio:
        return message.audio.file_name or f"audio_{message.audio.file_unique_id}.mp3"
    return ""


@RoxyBot.on_message(filters.private & filters.incoming & (filters.document | filters.video | filters.audio), group=3)
async def unzip_incoming_file_router(client: RoxyBot, message: Message):
    """Rule N1: show an "Unzip/Extract" button on ANY direct archive upload,
    and drive the active /unzip session straight through if one is waiting
    for this exact file. This handler is additional to (not a replacement
    for) archive/receiver.py's own queueing handler - the two serve
    different, complementary features on the same upload event (rule C14)."""
    filename = _incoming_filename(message)
    if not filename or not looks_like_archive_name(filename):
        return

    user_id = message.from_user.id
    multipart = detect_multipart(filename)
    if multipart:
        await handle_multipart_part(client, message, filename, multipart)
        return

    session = get_session(user_id)
    if session and session.stage == "awaiting_archive":
        await start_unzip_from_message(client, message)
        return
    if session and session.stage == "extracting":
        session.queue.append({"path": None, "message": message, "name": filename})
        lang = await _lang(session)
        await message.reply_text(uz("QUEUED", lang, filename, len(session.queue)))
        return

    # No active session - just offer the button (rule N1).
    kb = InlineKeyboardMarkup([[InlineKeyboardButton(uz("UNZIP_BUTTON"), callback_data=f"uz_offer_{message.id}")]])
    await message.reply_text(
        f"\U0001F5DC <b>This looks like an archive</b> (<code>{filename}</code>).", reply_markup=kb, quote=True
    )


@RoxyBot.on_callback_query(filters.regex(r"^uz_offer_(\d+)$"))
async def unzip_offer_callback(client: RoxyBot, callback_query: CallbackQuery):
    msg_id = int(callback_query.data.split("_")[-1])
    try:
        target = await client.get_messages(callback_query.message.chat.id, msg_id)
    except Exception:
        target = callback_query.message.reply_to_message
    if not target or not (target.document or target.video or target.audio):
        await callback_query.answer("\u274C Could not find that file anymore.", show_alert=True)
        return
    await callback_query.answer("\U0001F5DC Starting /unzip...")
    await start_unzip_from_message(client, target)


# ----------------------------------------------------------------
# Multi-part archive detection + join (rule N1)
# ----------------------------------------------------------------
async def handle_multipart_part(client: RoxyBot, message: Message, filename: str, multipart_info) -> None:
    base_key, idx, pkind = multipart_info
    user_id = message.from_user.id
    session = get_or_create_session(user_id, message.chat.id)
    lang = await _lang(session)

    if session.workdir is None:
        workdir = await workspace_mgr.create(message)
        if not workdir:
            await message.reply_text("\u23F3 Another operation is already running in this chat. Please wait or /cancel it first.")
            return
        session.workdir = workdir

    status = await message.reply_text(f"\U0001F4E5 <b>Downloading part #{idx}...</b>")
    local_path = await message.download(file_name=f"{session.workdir}/{filename}")
    await status.delete()

    group = session.multipart_groups.setdefault(base_key, {})
    group[idx] = local_path

    kb = InlineKeyboardMarkup([[InlineKeyboardButton(uz("JOIN_BUTTON"), callback_data=f"uz_join_{base_key}")]])
    await message.reply_text(uz("MULTIPART_DETECTED", lang, filename, idx, len(group)), reply_markup=kb)


@RoxyBot.on_callback_query(filters.regex(r"^uz_join_"))
async def unzip_join_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    session = get_session(user_id)
    base_key = callback_query.data[len("uz_join_"):]
    if not session or base_key not in session.multipart_groups:
        await callback_query.answer("\u274C Session expired.", show_alert=True)
        return
    lang = await _lang(session)
    parts = session.multipart_groups.pop(base_key)
    ordered_parts = [parts[i] for i in sorted(parts.keys())]
    await callback_query.answer()
    await callback_query.message.edit_text(uz("JOINING", lang, len(ordered_parts)))

    try:
        joined_path = os.path.join(session.workdir, os.path.basename(base_key))
        if base_key.endswith(".rar"):
            # rarfile follows standard .partN.rar / .rNN sibling-file naming on its
            # own - no manual byte-concatenation needed, just hand it the first part.
            joined_path = ordered_parts[0]
        else:
            with open(joined_path, "wb") as out:
                for part_path in ordered_parts:
                    with open(part_path, "rb") as pf:
                        shutil.copyfileobj(pf, out, length=1024 * 1024)
        session.archive_path = joined_path
        session.archive_display_name = os.path.basename(base_key)
        session.archive_size = sum(os.path.getsize(p) for p in ordered_parts if os.path.exists(p))
        session.archive_kind = detect_archive_kind(joined_path, session.archive_display_name)
        await _proceed_after_download(client, callback_query.message, session)
    except Exception as e:
        logger.error(f"/unzip multi-part join failed: {e}", exc_info=True)
        await callback_query.message.edit_text(uz("JOIN_FAILED", lang, str(e)))
        _cleanup_workspace(session)
        reset_session(user_id)


# ----------------------------------------------------------------
# Download + integrity + password gate (rule N1, N3, N6)
# ----------------------------------------------------------------
async def start_unzip_from_message(client: RoxyBot, message: Message) -> None:
    doc = message.document or message.video or message.audio
    user_id = message.from_user.id
    session = get_or_create_session(user_id, message.chat.id)
    lang = await _lang(session)

    if session.stage == "extracting":
        session.queue.append({"path": None, "message": message, "name": _incoming_filename(message)})
        await message.reply_text(uz("QUEUED", lang, _incoming_filename(message), len(session.queue)))
        return

    if not check_memory_for_file(doc.file_size):
        await message.reply_text("\u26A0\uFE0F Not enough free RAM right now to safely process this file. Please try again shortly.")
        return

    try:
        total, used, free = shutil.disk_usage(".")
        if free < doc.file_size * 3:
            await message.reply_text("\u26A0\uFE0F Not enough free disk space to safely extract this archive.")
            return
    except Exception:
        pass

    workdir = await workspace_mgr.create(message)
    if not workdir:
        await message.reply_text("\u23F3 Another operation is already running in this chat. Please wait or /cancel it first.")
        return
    session.workdir = workdir
    session.archive_display_name = _incoming_filename(message)

    status = await message.reply_text(f"\U0001F4E5 <b>Downloading</b> <code>{session.archive_display_name}</code>...")
    try:
        local_path = await message.download(file_name=f"{workdir}/{session.archive_display_name}")
    except Exception as e:
        await status.edit_text(f"\u274C <b>Download failed:</b> {e}")
        _cleanup_workspace(session)
        reset_session(user_id)
        return

    session.archive_path = local_path
    session.archive_size = doc.file_size
    session.archive_kind = detect_archive_kind(local_path, session.archive_display_name)
    await status.delete()

    if session.archive_kind == ArchiveKind.UNKNOWN:
        await message.reply_text(uz("NOT_AN_ARCHIVE", lang, "unknown"))
        _cleanup_workspace(session)
        reset_session(user_id)
        return

    await _proceed_after_download(client, message, session)


async def _proceed_after_download(client: RoxyBot, message: Message, session: UnzipSession) -> None:
    lang = await _lang(session)

    # corrupted-archive integrity test (rule N6)
    try:
        ok, detail = unzip_engine.test_integrity(session.archive_path, session.archive_kind)
    except ToolMissingError as e:
        await _send_tool_missing(message, session.archive_kind, e)
        _cleanup_workspace(session)
        reset_session(session.user_id)
        return
    if not ok:
        session.stage = "confirm_corrupt"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(uz("EXTRACT_PARTIAL_BTN", lang), callback_data="uz_corrupt_partial")],
            [InlineKeyboardButton(uz("CANCEL_BTN", lang), callback_data="uz_corrupt_cancel")],
        ])
        await message.reply_text(uz("CORRUPTED_ARCHIVE", lang, detail or "unknown error"), reply_markup=kb)
        return

    await _proceed_to_password_or_format(client, message, session)


@RoxyBot.on_callback_query(filters.regex(r"^uz_corrupt_"))
async def corrupt_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    session = get_session(user_id)
    if not session:
        return await callback_query.answer("Session expired.", show_alert=True)
    if callback_query.data == "uz_corrupt_partial":
        await callback_query.answer("\U0001F9F9 Will extract what is possible")
        await _proceed_to_password_or_format(client, callback_query.message, session)
    else:
        await callback_query.answer()
        await cancel_unzip_session(user_id)
        await callback_query.message.edit_text(uz("CANCELLED_NOTICE"))


async def _proceed_to_password_or_format(client: RoxyBot, message: Message, session: UnzipSession) -> None:
    lang = await _lang(session)
    try:
        needs_pwd = unzip_engine.needs_password(session.archive_path, session.archive_kind)
    except ToolMissingError as e:
        await _send_tool_missing(message, session.archive_kind, e)
        _cleanup_workspace(session)
        reset_session(session.user_id)
        return

    if needs_pwd:
        session.stage = "awaiting_password"
        await _ask_password(message, session)
        return

    try:
        session.entries = unzip_engine.list_entries(session.archive_path, session.archive_kind)
    except ToolMissingError as e:
        await _send_tool_missing(message, session.archive_kind, e)
        _cleanup_workspace(session)
        reset_session(session.user_id)
        return
    except CorruptArchiveError as e:
        await message.reply_text(f"\u274C <b>Corrupt archive:</b> {e}")
        _cleanup_workspace(session)
        reset_session(session.user_id)
        return

    await _proceed_to_format_question(client, message, session)


# ======================================================================
# N3 - password handling
# ======================================================================
def _password_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(uz("TRY_COMMON", lang), callback_data="uz_pwd_common")],
        [InlineKeyboardButton(uz("USE_SAVED", lang), callback_data="uz_pwd_saved")],
        [InlineKeyboardButton(uz("CANCEL_BTN", lang), callback_data="uz_pwd_cancel")],
    ])


async def _ask_password(message: Message, session: UnzipSession) -> None:
    lang = await _lang(session)
    await message.reply_text(
        uz("ASK_PASSWORD", lang, session.password_attempts + 1, session.max_password_attempts),
        reply_markup=_password_keyboard(lang),
    )


async def _try_password_value(client: RoxyBot, message: Message, session: UnzipSession, password: str) -> bool:
    """Returns True on success (and advances the flow); False on failure
    (and replies with an error, incrementing the attempt counter)."""
    lang = await _lang(session)
    try:
        entries = unzip_engine.list_entries(session.archive_path, session.archive_kind, password)
    except (WrongPasswordError, PasswordRequiredError):
        session.password_attempts += 1
        if session.password_attempts >= session.max_password_attempts:
            await message.reply_text(uz("PASSWORD_MAX_ATTEMPTS", lang))
            await cancel_unzip_session(session.user_id)
            return False
        await message.reply_text(
            uz("WRONG_PASSWORD", lang, session.password_attempts, session.max_password_attempts),
            reply_markup=_password_keyboard(lang),
        )
        return False
    except ToolMissingError as e:
        await _send_tool_missing(message, session.archive_kind, e)
        await cancel_unzip_session(session.user_id)
        return False
    except CorruptArchiveError as e:
        await message.reply_text(f"\u274C <b>Corrupt archive:</b> {e}")
        await cancel_unzip_session(session.user_id)
        return False

    session.password = password
    session.entries = entries
    save_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton(uz("SAVE_THIS_PASSWORD", lang), callback_data="uz_pwd_save_yes"),
        InlineKeyboardButton("\u274C", callback_data="uz_pwd_save_no"),
    ]])
    await message.reply_text(uz("PASSWORD_ACCEPTED", lang), reply_markup=save_kb)
    await _proceed_to_format_question(client, message, session)
    return True


@RoxyBot.on_message(
    filters.text & filters.private & get_non_command_filter() &
    filters.create(lambda _, __, m: bool(m.from_user) and get_session(m.from_user.id) is not None and
                    get_session(m.from_user.id).stage in
                    ("awaiting_password", "awaiting_filter_name", "awaiting_rename")),
    group=8,
)
async def unzip_text_input(client: RoxyBot, message: Message):
    session = get_session(message.from_user.id)
    if not session:
        return
    text = message.text.strip()

    if session.stage == "awaiting_password":
        await _try_password_value(client, message, session, text)
        return

    if session.stage == "awaiting_filter_name":
        session.filter_query = text
        session.stage = "panel"
        await _show_panel(client, message, session, as_new_message=True)
        return

    if session.stage == "awaiting_rename":
        if text.lower() == "keep":
            session.rename_mode, session.rename_value = "keep", ""
        elif text.startswith("+"):
            session.rename_mode, session.rename_value = "prefix", text[1:]
        elif text.endswith("+"):
            session.rename_mode, session.rename_value = "suffix", text[:-1]
        else:
            session.rename_mode, session.rename_value = "prefix", text
        session.stage = "panel"
        await message.reply_text("\u270F\uFE0F Rename option saved.")
        await _show_panel(client, message, session, as_new_message=True)
        return


@RoxyBot.on_callback_query(filters.regex("^uz_pwd_common$"))
async def pwd_try_common(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if not session or session.stage != "awaiting_password":
        return await callback_query.answer("Session expired.", show_alert=True)
    lang = await _lang(session)
    await callback_query.answer(uz("COMMON_TRY_RESULT", lang, len(passwords.COMMON_PASSWORDS)))
    for pwd in passwords.COMMON_PASSWORDS:
        try:
            entries = unzip_engine.list_entries(session.archive_path, session.archive_kind, pwd)
        except ToolMissingError as e:
            await _send_tool_missing(callback_query.message, session.archive_kind, e)
            await cancel_unzip_session(session.user_id)
            return
        except Exception:
            continue
        session.password = pwd
        session.entries = entries
        await callback_query.message.reply_text(uz("PASSWORD_ACCEPTED", lang))
        await _proceed_to_format_question(client, callback_query.message, session)
        return
    session.password_attempts += 1
    if session.password_attempts >= session.max_password_attempts:
        await callback_query.message.reply_text(uz("PASSWORD_MAX_ATTEMPTS", lang))
        await cancel_unzip_session(session.user_id)
        return
    await callback_query.message.reply_text(
        uz("WRONG_PASSWORD", lang, session.password_attempts, session.max_password_attempts),
        reply_markup=_password_keyboard(lang),
    )


@RoxyBot.on_callback_query(filters.regex("^uz_pwd_saved$"))
async def pwd_try_saved(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if not session or session.stage != "awaiting_password":
        return await callback_query.answer("Session expired.", show_alert=True)
    lang = await _lang(session)
    saved = await passwords.list_passwords(session.user_id)
    if not saved:
        await callback_query.answer(uz("NO_SAVED_PASSWORDS", lang), show_alert=True)
        return
    await callback_query.answer()
    for pwd in saved:
        try:
            entries = unzip_engine.list_entries(session.archive_path, session.archive_kind, pwd)
        except Exception:
            continue
        session.password = pwd
        session.entries = entries
        await callback_query.message.reply_text(uz("PASSWORD_ACCEPTED", lang))
        await _proceed_to_format_question(client, callback_query.message, session)
        return
    await callback_query.message.reply_text("\u274C None of your saved passwords worked.", reply_markup=_password_keyboard(lang))


@RoxyBot.on_callback_query(filters.regex("^uz_pwd_cancel$"))
async def pwd_cancel(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer()
    await cancel_unzip_session(callback_query.from_user.id)
    await callback_query.message.edit_text(uz("CANCELLED_NOTICE"))


@RoxyBot.on_callback_query(filters.regex("^uz_pwd_save_(yes|no)$"))
async def pwd_save_prompt(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    lang = await _lang(session) if session else "eng"
    if callback_query.data.endswith("yes") and session and session.password:
        await passwords.save_password(session.user_id, session.password)
        await callback_query.answer(uz("PASSWORD_SAVED", lang))
    else:
        await callback_query.answer()
    try:
        await callback_query.message.delete()
    except Exception:
        pass


# ======================================================================
# N4 - the "Photo Format or Document Format" question (CRITICAL UX)
# ======================================================================
def _format_keyboard(lang: str, remember: bool) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(uz("FORMAT_PHOTO_BTN", lang), callback_data="uz_fmt_photo"),
         InlineKeyboardButton(uz("FORMAT_DOCUMENT_BTN", lang), callback_data="uz_fmt_document")],
        [InlineKeyboardButton(uz("FORMAT_REMEMBER_ON" if remember else "FORMAT_REMEMBER_OFF", lang),
                               callback_data="uz_fmt_remember")],
        [InlineKeyboardButton(uz("FORMAT_CANCEL_BTN", lang), callback_data="uz_fmt_cancel")],
    ])


async def _proceed_to_format_question(client: RoxyBot, message: Message, session: UnzipSession) -> None:
    lang = await _lang(session)

    if dataBASE.MONGODB_URI:
        default_fmt = await db.get_unzip_format(session.user_id)
        if default_fmt in ("photo", "document"):
            session.output_format = default_fmt
            session.remember_format = True
            await _after_format_chosen(client, message, session)
            return

    session.stage = "awaiting_format"
    await message.reply_text(
        uz("ASK_FORMAT", lang, session.archive_display_name, archive_engine.format_size(session.archive_size)),
        reply_markup=_format_keyboard(lang, session.remember_format),
    )


@RoxyBot.on_callback_query(filters.regex("^uz_fmt_"))
async def format_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    session = get_session(user_id)
    if not session:
        return await callback_query.answer("Session expired.", show_alert=True)
    lang = await _lang(session)
    action = callback_query.data[len("uz_fmt_"):]

    if action == "cancel":
        await callback_query.answer()
        await cancel_unzip_session(user_id)
        await callback_query.message.edit_text(uz("CANCELLED_NOTICE", lang))
        return

    if action == "remember":
        session.remember_format = not session.remember_format
        await callback_query.answer()
        await callback_query.message.edit_reply_markup(_format_keyboard(lang, session.remember_format))
        return

    if action in ("photo", "document"):
        session.output_format = action
        await callback_query.answer(f"\u2705 {action.title()} Format selected!")
        if session.remember_format and dataBASE.MONGODB_URI:
            await db.set_unzip_format(user_id, action)
            await callback_query.message.reply_text(uz("FORMAT_REMEMBERED", lang))
        await _after_format_chosen(client, callback_query.message, session)


async def _after_format_chosen(client: RoxyBot, message: Message, session: UnzipSession) -> None:
    if not session.entries:
        try:
            session.entries = unzip_engine.list_entries(session.archive_path, session.archive_kind, session.password)
        except ToolMissingError as e:
            await _send_tool_missing(message, session.archive_kind, e)
            await cancel_unzip_session(session.user_id)
            return
        except CorruptArchiveError as e:
            await message.reply_text(f"\u274C <b>Corrupt archive:</b> {e}")
            await cancel_unzip_session(session.user_id)
            return

    session.selected = {e.name for e in session.entries if not e.is_dir}
    dangerous = [e.name for e in session.entries if e.dangerous]
    if dangerous and not session.allow_dangerous:
        lang = await _lang(session)
        session.stage = "confirm_danger"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(uz("DANGEROUS_CONFIRM", lang), callback_data="uz_danger_confirm")],
            [InlineKeyboardButton(uz("CANCEL_BTN", lang), callback_data="uz_danger_cancel")],
        ])
        await message.reply_text(uz("DANGEROUS_WARNING", lang, ", ".join(dangerous[:10])), reply_markup=kb)
        return

    await _show_panel(client, message, session, as_new_message=True)


@RoxyBot.on_callback_query(filters.regex("^uz_danger_"))
async def danger_callback(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if not session:
        return await callback_query.answer("Session expired.", show_alert=True)
    if callback_query.data == "uz_danger_confirm":
        session.allow_dangerous = True
        await callback_query.answer("\u26A0\uFE0F Confirmed")
        await _show_panel(client, callback_query.message, session, as_new_message=True)
    else:
        await callback_query.answer()
        await cancel_unzip_session(session.user_id)
        await callback_query.message.edit_text(uz("CANCELLED_NOTICE"))


# ======================================================================
# N5 - the extraction panel
# ======================================================================
async def _render_panel_text(session: UnzipSession) -> str:
    lang = await _lang(session)
    summary = build_tree_summary(session.entries)
    visible = filter_entries(session.entries, session.filter_type, session.filter_query)
    visible = sort_entries(visible, session.sort_mode)
    tree_txt = render_tree_text(visible)
    body = uz("TREE_PREVIEW", lang, summary["folder_count"], summary["file_count"], summary["total_size"],
              summary["ratio"], tree_txt)
    sel_count = len(session.selected)
    return (f"{uz('PANEL_TITLE', lang)}\n\n{body}\n\n"
            f"<blockquote>Selected: {sel_count}/{summary['file_count']} \u00b7 Format: {session.output_format}</blockquote>")


async def _render_panel_keyboard(session: UnzipSession) -> InlineKeyboardMarkup:
    lang = await _lang(session)
    rows = [
        [InlineKeyboardButton(uz("SELECT_ALL", lang), callback_data="uz_panel_selectall"),
         InlineKeyboardButton(uz("SELECT_NONE", lang), callback_data="uz_panel_selectnone"),
         InlineKeyboardButton(uz("SELECT_INVERT", lang), callback_data="uz_panel_invert")],
        [InlineKeyboardButton("\U0001F5BC", callback_data="uz_panel_filter_images"),
         InlineKeyboardButton("\U0001F3A5", callback_data="uz_panel_filter_videos"),
         InlineKeyboardButton("\U0001F3B5", callback_data="uz_panel_filter_audio"),
         InlineKeyboardButton("\U0001F4C4", callback_data="uz_panel_filter_documents"),
         InlineKeyboardButton("\U0001F4D5", callback_data="uz_panel_filter_pdfs"),
         InlineKeyboardButton("\u267B\uFE0F", callback_data="uz_panel_filter_clear")],
        [InlineKeyboardButton(uz("FILTER_BY_NAME", lang), callback_data="uz_panel_filtername")],
        [InlineKeyboardButton(uz("KEEP_STRUCTURE_ON", lang) if session.keep_structure else uz("KEEP_STRUCTURE_OFF", lang),
                               callback_data="uz_panel_keepstruct")],
    ]
    if session.output_format == "photo":
        rows.append([InlineKeyboardButton(uz("ALBUM_MODE_ON", lang) if session.album_mode else uz("ALBUM_MODE_OFF", lang),
                                           callback_data="uz_panel_album")])
    rows.append([InlineKeyboardButton(uz("RENAME_BTN", lang), callback_data="uz_panel_rename"),
                 InlineKeyboardButton(uz("DUPLICATES_BTN", lang, session.dup_policy), callback_data="uz_panel_dup")])
    rows.append([InlineKeyboardButton(uz("NESTED_BTN", lang, "ON" if session.extract_inner else "OFF"),
                                       callback_data="uz_panel_nested"),
                 InlineKeyboardButton(uz("REPACK_BTN", lang), callback_data="uz_panel_repack")])
    rows.append([InlineKeyboardButton(uz("EXTRACT_BTN", lang), callback_data="uz_panel_extract")])
    rows.append([InlineKeyboardButton(uz("CANCEL_BTN", lang), callback_data="uz_panel_cancel")])
    return InlineKeyboardMarkup(rows)


async def _show_panel(client: RoxyBot, message: Message, session: UnzipSession, as_new_message: bool = False) -> None:
    session.stage = "panel"
    text = await _render_panel_text(session)
    kb = await _render_panel_keyboard(session)
    if as_new_message:
        await message.reply_text(text, reply_markup=kb)
    else:
        await message.edit_text(text, reply_markup=kb)


@RoxyBot.on_callback_query(filters.regex("^uz_panel_"))
async def panel_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    session = get_session(user_id)
    if not session or session.stage != "panel":
        return await callback_query.answer("Session expired. Use /unzip again.", show_alert=True)
    action = callback_query.data[len("uz_panel_"):]
    visible = {e.name for e in filter_entries(session.entries, session.filter_type, session.filter_query)}

    if action == "selectall":
        session.selected |= visible
    elif action == "selectnone":
        session.selected -= visible
    elif action == "invert":
        session.selected = (session.selected - visible) | (visible - session.selected)
    elif action.startswith("filter_"):
        ftype = action[len("filter_"):]
        session.filter_type = None if ftype == "clear" else ftype
    elif action == "filtername":
        session.stage = "awaiting_filter_name"
        await callback_query.answer()
        await callback_query.message.reply_text("\U0001F522 Send the text/extension to filter by (or /cancel).")
        return
    elif action == "keepstruct":
        session.keep_structure = not session.keep_structure
    elif action == "album":
        session.album_mode = not session.album_mode
    elif action == "dup":
        order = ["auto_rename", "skip", "overwrite"]
        session.dup_policy = order[(order.index(session.dup_policy) + 1) % len(order)]
    elif action == "nested":
        session.extract_inner = not session.extract_inner
    elif action == "rename":
        session.stage = "awaiting_rename"
        await callback_query.answer()
        await callback_query.message.reply_text(
            "\u270F\uFE0F Send <code>+prefix</code> for a prefix, <code>suffix+</code> for a suffix, "
            "or <code>keep</code> to reset (or /cancel)."
        )
        return
    elif action == "repack":
        await _start_repack_flow(client, callback_query)
        return
    elif action == "extract":
        await callback_query.answer("\U0001F680 Starting extraction...")
        await begin_extraction(client, callback_query.message, session)
        return
    elif action == "cancel":
        await callback_query.answer()
        await cancel_unzip_session(user_id)
        await callback_query.message.edit_text(uz("CANCELLED_NOTICE"))
        return

    await callback_query.answer()
    try:
        await callback_query.message.edit_text(await _render_panel_text(session), reply_markup=await _render_panel_keyboard(session))
    except Exception:
        pass


# ----------------------------------------------------------------
# "Send as new archive" repack (rule N5, reuses archive/engine.py - rule C12)
# ----------------------------------------------------------------
async def _start_repack_flow(client: RoxyBot, callback_query: CallbackQuery) -> None:
    session = get_session(callback_query.from_user.id)
    lang = await _lang(session)
    rows = [[InlineKeyboardButton("\U0001F4E6 ZIP", callback_data="uz_repack_zip"),
             InlineKeyboardButton("\U0001F4DA TAR.GZ", callback_data="uz_repack_tar")]]
    if archive_engine.is_7z_available():
        rows.append([InlineKeyboardButton("\U0001F5DC\uFE0F 7z", callback_data="uz_repack_7z")])
    rows.append([InlineKeyboardButton(uz("CANCEL_BTN", lang), callback_data="uz_repack_cancel")])
    await callback_query.answer()
    await callback_query.message.reply_text("\U0001F4E6 Choose the new archive format:", reply_markup=InlineKeyboardMarkup(rows))


@RoxyBot.on_callback_query(filters.regex("^uz_repack_"))
async def repack_callback(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if not session:
        return await callback_query.answer("Session expired.", show_alert=True)
    action = callback_query.data[len("uz_repack_"):]

    if action == "cancel":
        await callback_query.answer()
        await callback_query.message.delete()
        return

    fmt = {"zip": "zip", "tar": "tar", "7z": "7z"}.get(action)
    if not fmt:
        return await callback_query.answer()

    await callback_query.answer("\U0001F4E6 Repacking...")
    await callback_query.message.edit_text("\U0001F4E6 <b>Extracting and repacking selected files...</b>")
    stage_dir = os.path.join(session.workdir, "repack_stage")
    try:
        result = await unzip_engine.extract(
            session.archive_path, session.archive_kind, stage_dir,
            password=session.password, select_names=session.selected or None,
            dup_policy=session.dup_policy, skip_junk=session.skip_junk, allow_dangerous=True,
        )
        archive_name = os.path.splitext(session.archive_display_name)[0] + "_repacked"
        if fmt == "7z":
            new_path = await archive_engine.create_7z(result.extracted_files, archive_name)
        elif fmt == "zip":
            new_path = await archive_engine.create_zip(result.extracted_files, archive_name)
        else:
            new_path = await archive_engine.create_tar(result.extracted_files, archive_name)
        await callback_query.message.reply_document(
            new_path,
            caption=f"\U0001F4E6 <b>Repacked as {fmt.upper()}</b>\n\n\u26A1 PDF & Zip Maker Toolkit Bot",
        )
        archive_engine.cleanup_archive(new_path)
    except Exception as e:
        logger.error(f"/unzip repack failed: {e}", exc_info=True)
        await callback_query.message.reply_text(f"\u274C Repack failed: {e}")
    finally:
        shutil.rmtree(stage_dir, ignore_errors=True)

    await _show_panel(client, callback_query.message, session, as_new_message=True)


# ======================================================================
# N6/N7 - extraction with live progress + pause/resume/cancel
# ======================================================================
def _running_keyboard(session: UnzipSession) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[
        InlineKeyboardButton("\u25B6 Resume" if session.paused else "\u23F8 Pause",
                              callback_data="uz_resume" if session.paused else "uz_pause"),
        InlineKeyboardButton("\u274C Cancel", callback_data="uz_cancel_running"),
    ]])


@RoxyBot.on_callback_query(filters.regex("^uz_pause$"))
async def pause_cb(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if session:
        session.paused = True
    await callback_query.answer("\u23F8 Paused")


@RoxyBot.on_callback_query(filters.regex("^uz_resume$"))
async def resume_cb(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if session:
        session.paused = False
    await callback_query.answer("\u25B6 Resumed")


@RoxyBot.on_callback_query(filters.regex("^uz_cancel_running$"))
async def cancel_running_cb(client: RoxyBot, callback_query: CallbackQuery):
    session = get_session(callback_query.from_user.id)
    if session:
        session.cancelled = True
    await callback_query.answer("\u274C Cancelling...")


def _nest_depth_available(session: UnzipSession) -> bool:
    limits.refresh()
    return session.nest_depth < limits.max_depth


async def _extract_inner_archive(session: UnzipSession, inner_path: str, parent_dir: str) -> None:
    """Depth-limited nested-archive extraction (rule N5)."""
    if not _nest_depth_available(session):
        return
    session.nest_depth += 1
    sub_dir = inner_path + "__inner"
    try:
        kind = detect_archive_kind(inner_path)
        if kind == ArchiveKind.UNKNOWN:
            return
        pwd = None
        try:
            if unzip_engine.needs_password(inner_path, kind):
                pwd = session.password  # best-effort: try the outer archive's password
                unzip_engine.list_entries(inner_path, kind, pwd)
        except Exception:
            return  # cannot auto-unlock - leave it as a regular (undecoded) file

        result = await unzip_engine.extract(
            inner_path, kind, sub_dir, password=pwd, dup_policy=session.dup_policy,
            skip_junk=session.skip_junk, allow_dangerous=session.allow_dangerous,
        )
        for fp in result.extracted_files:
            rel = os.path.relpath(fp, sub_dir)
            dest = os.path.join(parent_dir, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.move(fp, dest)
            if session.extract_inner and looks_like_archive_name(dest) and _nest_depth_available(session):
                await _extract_inner_archive(session, dest, parent_dir)
        try:
            os.remove(inner_path)
        except Exception:
            pass
    except ToolMissingError:
        pass  # leave the inner archive as a plain file
    except Exception as e:
        logger.warning(f"Nested archive extraction failed for {inner_path}: {e}")
    finally:
        shutil.rmtree(sub_dir, ignore_errors=True)
        session.nest_depth -= 1


async def begin_extraction(client: RoxyBot, message: Message, session: UnzipSession) -> None:
    lang = await _lang(session)
    session.stage = "extracting"
    session.paused = False
    session.cancelled = False
    extract_dir = os.path.join(session.workdir, "extracted")
    os.makedirs(extract_dir, exist_ok=True)

    status_msg = await message.edit_text(
        uz("EXTRACTING_STATUS", lang, _create_progress_bar(0, 1), 0, len(session.selected) or 1, ""),
        reply_markup=_running_keyboard(session),
    )
    start_time = time.time()

    async def extract_progress(done, total, name):
        try:
            await status_msg.edit_text(
                uz("EXTRACTING_STATUS", lang, _create_progress_bar(done, total), done, total, name),
                reply_markup=_running_keyboard(session),
            )
        except Exception:
            pass

    try:
        result = await unzip_engine.extract(
            session.archive_path, session.archive_kind, extract_dir,
            password=session.password, select_names=session.selected or None,
            dup_policy=session.dup_policy, skip_junk=session.skip_junk,
            skip_hidden=session.skip_hidden, allow_dangerous=session.allow_dangerous,
            progress_cb=extract_progress,
            should_pause=lambda: session.paused, should_cancel=lambda: session.cancelled,
        )
    except ToolMissingError as e:
        await _send_tool_missing(message, session.archive_kind, e)
        await cancel_unzip_session(session.user_id)
        return
    except (WrongPasswordError, PasswordRequiredError, CorruptArchiveError) as e:
        await status_msg.edit_text(f"\u274C {e}")
        await cancel_unzip_session(session.user_id)
        return
    except Exception as e:
        # never leave the status message spinning on an unexpected engine error
        logger.error(f"/unzip extraction failed: {e}", exc_info=True)
        try:
            await status_msg.edit_text(f"\u274C Extraction failed: {e}")
        except Exception:
            pass
        await cancel_unzip_session(session.user_id)
        return

    if result.cancelled or session.cancelled:
        await status_msg.edit_text(uz("CANCELLED_NOTICE", lang))
        await cancel_unzip_session(session.user_id)
        await _process_next_queued(client, message, session.user_id, session.chat_id)
        return

    if result.limit_hit:
        try:
            await status_msg.edit_text(uz("LIMIT_HIT", lang, result.limit_hit))
        except Exception:
            pass

    # nested archive detection (rule N5)
    if session.extract_inner:
        for fp in list(result.extracted_files):
            if looks_like_archive_name(fp) and os.path.exists(fp):
                await _extract_inner_archive(session, fp, extract_dir)

    final_files = []
    for root, _, files in os.walk(extract_dir):
        for fname in files:
            final_files.append(os.path.join(root, fname))
    total_bytes = sum(os.path.getsize(f) for f in final_files if os.path.exists(f))

    await status_msg.edit_text(uz("UPLOADING_STATUS", lang, _create_progress_bar(0, 1), 0, len(final_files) or 1))

    async def upload_progress(done, total, name):
        try:
            await status_msg.edit_text(
                uz("UPLOADING_STATUS", lang, _create_progress_bar(done, total), done, total),
                reply_markup=_running_keyboard(session),
            )
        except Exception:
            pass

    deliver_stats = await deliver_files(client, session, final_files, progress_cb=upload_progress)

    elapsed = max(time.time() - start_time, 0.01)
    speed = f"{archive_engine.format_size(total_bytes / elapsed)}/s"
    from admin.dashboard import format_uptime
    summary = uz(
        "SUMMARY_CARD", lang, deliver_stats["sent"], deliver_stats["photos"], deliver_stats["documents"],
        deliver_stats["videos"], deliver_stats["audio"], len(result.skipped) + deliver_stats["skipped"],
        deliver_stats["failed"] + len(result.failed), archive_engine.format_size(total_bytes),
        format_uptime(elapsed) or "< 1m", speed,
    )
    await status_msg.edit_text(summary, reply_markup=_result_actions_keyboard(session))

    if dataBASE.MONGODB_URI:
        await db.bump_extraction_stats(session.user_id, files=len(final_files), bytes_=total_bytes)
    await _log_extraction(client, session, len(final_files), total_bytes)

    _cleanup_workspace(session)
    session.stage = "done"
    await _process_next_queued(client, message, session.user_id, session.chat_id)


async def _process_next_queued(client: RoxyBot, message: Message, user_id: int, chat_id: int) -> None:
    """Multi-archive queueing (rule N1): process the next queued archive, if any."""
    session = get_session(user_id)
    queued = session.queue if session else []
    reset_session(user_id)
    if not queued:
        return
    next_item = queued.pop(0)
    new_session = get_or_create_session(user_id, chat_id)
    new_session.queue = queued
    next_message = next_item.get("message")
    if next_message:
        await next_message.reply_text("\U0001F504 <b>Starting the next queued archive...</b>")
        await start_unzip_from_message(client, next_message)
    elif next_item.get("path"):
        # queued from start_unzip_from_local_file (no source message to
        # reply to) - tell the user instead of silently dropping it.
        try:
            await client.send_message(
                chat_id,
                f"\u23F8 Queued file <code>{next_item.get('name') or 'archive'}</code> was not "
                "processed automatically - send /unzip again to extract it.",
            )
        except Exception as e:
            logger.warning(f"Could not notify user about dropped queue item: {e}")


# ======================================================================
# N5/N8 - result actions ("Make shareable links", "Open in PDF Tools",
# "Images to PDF", "Send to log channel")
# ======================================================================
def _result_actions_keyboard(session: UnzipSession):
    rows = [[InlineKeyboardButton(uz("SHAREABLE_LINKS_BTN"), callback_data="uz_result_links")]]
    if any(n.lower().endswith(".pdf") for n in session.sent_names):
        rows.append([InlineKeyboardButton(uz("OPEN_PDF_TOOLS_BTN"), callback_data="uz_result_pdftools")])
    if any(classify_extension(n) == "images" for n in session.sent_names):
        rows.append([InlineKeyboardButton(uz("IMAGES_TO_PDF_BTN"), callback_data="uz_result_img2pdf")])
    if getattr(session, "last_sent_refs", None):
        rows.append([InlineKeyboardButton(uz("DEEP_LINK_BTN"), callback_data="uz_result_deeplink")])
    if session.user_id in dm.ADMINS:
        rows.append([InlineKeyboardButton(uz("LOG_CHANNEL_BTN"), callback_data="uz_result_logchan")])
    return InlineKeyboardMarkup(rows)


@RoxyBot.on_callback_query(filters.regex("^uz_result_links$"))
async def result_links_cb(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer()
    await callback_query.message.reply_text(
        "\U0001F517 Reply to any of the files I just sent you with /share to create a shareable link "
        "(reuses the same share-link system as /create)."
    )


@RoxyBot.on_callback_query(filters.regex("^uz_result_pdftools$"))
async def result_pdftools_cb(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer()
    await callback_query.message.reply_text(
        "\U0001F4C4 Reply to any extracted PDF with a PDF command, or just forward it back to me - "
        "the PDF tools keyboard appears automatically whenever I see a PDF document."
    )


@RoxyBot.on_callback_query(filters.regex("^uz_result_img2pdf$"))
async def result_img2pdf_cb(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer()
    await callback_query.message.reply_text(
        "\U0001F5BC Forward the extracted images back to me (or reply to them) to add them to your "
        "Images \u2192 PDF queue, then send /hd for high quality or just continue normally."
    )


@RoxyBot.on_callback_query(filters.regex("^uz_result_deeplink$"))
async def result_deeplink_cb(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    session = get_session(user_id)
    refs = getattr(session, "last_sent_refs", None) if session else None
    if not refs:
        return await callback_query.answer("No delivered files found for this session anymore.", show_alert=True)
    file_id, file_name, file_size = next((r for r in refs if r[0]), (None, None, 0))
    if not file_id:
        return await callback_query.answer("Could not create a deep link for this file type.", show_alert=True)

    from archive.sharelinks import shared_links, generate_link_id
    from datetime import datetime, timedelta
    link_id = generate_link_id()
    shared_links[link_id] = {
        "file_id": file_id, "file_name": file_name, "file_size": file_size, "user_id": user_id,
        "expires": datetime.now() + timedelta(days=7), "downloads": 0, "max_downloads": 100,
        "created": datetime.now(),
    }
    bot_me = await client.get_me()
    link = f"https://t.me/{bot_me.username}?start=dl_{link_id}"
    await callback_query.answer()
    await callback_query.message.reply_text(f"\U0001F517 <b>Deep link created</b> (valid 7 days):\n\n<code>{link}</code>")


@RoxyBot.on_callback_query(filters.regex("^uz_result_logchan$"))
async def result_logchan_cb(client: RoxyBot, callback_query: CallbackQuery):
    if callback_query.from_user.id not in dm.ADMINS:
        return await callback_query.answer("Admins only!", show_alert=True)
    from core.ledger import log
    try:
        if log.LOG_CHANNEL:
            await client.send_message(int(log.LOG_CHANNEL), f"\U0001F4E6 /unzip result (admin forward):\n\n{callback_query.message.text}")
            await callback_query.answer("\u2705 Sent to log channel")
        else:
            await callback_query.answer("No LOG_CHANNEL configured.", show_alert=True)
    except Exception as e:
        await callback_query.answer(f"Failed: {e}", show_alert=True)


async def _log_extraction(client: RoxyBot, session: UnzipSession, file_count: int, total_bytes: int) -> None:
    """Log-channel entry per extraction (rule N8)."""
    try:
        from core.ledger import log
        if not log.LOG_CHANNEL:
            return
        await client.send_message(
            int(log.LOG_CHANNEL),
            f"\U0001F5DC <b>/unzip extraction</b>\n\n"
            f"<blockquote>\U0001F464 User: <code>{session.user_id}</code>\n"
            f"\U0001F4C1 Archive: <code>{session.archive_display_name}</code>\n"
            f"\U0001F4CA Archive size: {archive_engine.format_size(session.archive_size)}\n"
            f"\U0001F4C4 Files extracted: {file_count}\n"
            f"\U0001F4E4 Delivered size: {archive_engine.format_size(total_bytes)}\n"
            f"\U0001F5BC Format: {session.output_format}</blockquote>",
        )
    except Exception as e:
        logger.debug(f"Could not send /unzip log entry: {e}")


# ======================================================================
# Hand-off helper for downloader/fetcher.py's "🗜 Unzip / Extract" route
# ======================================================================
async def start_unzip_from_local_file(client: RoxyBot, message: Message, local_path: str, filename: str) -> None:
    """Called from downloader/fetcher.py after a URL download, when the user
    taps "Unzip / Extract" on an already-downloaded local file (rule N1)."""
    user_id = message.from_user.id
    session = get_or_create_session(user_id, message.chat.id)
    if session.stage == "extracting":
        session.queue.append({"path": local_path, "message": None, "name": filename})
        lang = await _lang(session)
        await message.reply_text(uz("QUEUED", lang, filename, len(session.queue)))
        return

    workdir = await workspace_mgr.create(message)
    if not workdir:
        workdir = os.path.dirname(local_path)
    session.workdir = workdir
    session.archive_path = local_path
    session.archive_display_name = filename
    session.archive_size = os.path.getsize(local_path) if os.path.exists(local_path) else 0
    session.archive_kind = detect_archive_kind(local_path, filename)
    await _proceed_after_download(client, message, session)

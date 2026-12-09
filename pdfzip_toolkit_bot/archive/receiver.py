# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Smart file receiver (rule C14)                               │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: ZIP BOT plugins/roxybot_filehandler.py +            │
# │            ZIP BOT plugins/roxybot_audiohandler.py +           │
# │            PDF BOT dispatch/inbox.py (documents_receiver)      │
# │                                                                 │
# │  ONE smart receiver, split across two cooperating functions:   │
# │   - pdftools/inbox.py's documents_receiver (group=1) owns      │
# │     *.pdf and every PDF-convertible document extension         │
# │     (images, office docs, ConvertAPI formats) -> PDF pipeline. │
# │   - THIS module's generic_document_receiver (group=2) owns     │
# │     every OTHER document extension (zip, rar, 7z, apk, exe,    │
# │     mp3-as-document, etc.) -> archive queue (ZIP BOT A3).      │
# │  The two filters are mutually exclusive by extension, so no    │
# │  document is ever processed twice (rule 2: no competing        │
# │  handlers for the same event).                                 │
# │  Video / audio / voice have no PDF-side equivalent, so they    │
# │  always go straight to the archive queue (ZIP BOT A3/A11).     │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import time
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.enums import ChatAction

from archive.engine import engine
from tracer import logger

DOWNLOAD_PATH = "downloads"
os.makedirs(DOWNLOAD_PATH, exist_ok=True)

# Extensions owned by the PDF pipeline (pdftools/inbox.py) - kept in sync with that module.
_PDF_OWNED_EXT = {".pdf", ".jpg", ".png", ".jpeg", ".xps", ".cbz", ".fb2", ".epub", ".oxps",
                  ".ps", ".docx", ".doc", ".odt", ".rtf",
                  ".csv", ".log", ".mpp", ".xml", ".mpt", ".pot", ".pps", ".ppt", ".pub", ".vdx",
                  ".vsd", ".vst", ".wpd", ".wps", ".wri", ".xlt", ".xls", ".ppsx", ".pptx", ".xlsb",
                  ".xlsx", ".xltx", ".potx", ".vsdx", ".vstx"}


def _not_pdf_owned(_, __, message: Message) -> bool:
    if not message.document or not message.document.file_name:
        return True  # no filename -> can't be matched by the PDF pipeline's extension checks
    _, ext = os.path.splitext(message.document.file_name)
    return ext.lower() not in _PDF_OWNED_EXT


not_pdf_owned_document = filters.create(_not_pdf_owned)

# Per-user file queue (archive /create flow consumes this, rule C12/A3)
user_files = {}
# Pinned summary message ids per user (ZIP BOT A7)
pinned_messages = {}


def create_progress_bar(current: int, total: int, width: int = 10) -> str:
    """Retro checkbox progress bar (rule C11 - kept as the one shared style)."""
    percentage = (current / total) * 100 if total else 0
    filled = int(width * current // total) if total else 0
    bar = '☒' * filled + '☐' * (width - filled)
    return f"[{bar}] {percentage:.1f}%"


def file_buttons(file_index: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Remove this file", callback_data=f"roxybot_cancel_file_{file_index}")]])


def summary_buttons() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("🗑️ Cancel All", callback_data="roxybot_clear_all")]])


async def update_pinned_message(client: RoxyBot, chat_id: int, user_id: int):
    """Update or create the pinned file-queue summary message (ZIP BOT A7)."""
    if user_id not in user_files or not user_files[user_id]:
        if user_id in pinned_messages:
            try:
                await client.delete_messages(chat_id, pinned_messages[user_id])
            except Exception:
                pass
            del pinned_messages[user_id]
        return

    file_count = len(user_files[user_id])
    total_size = sum(os.path.getsize(f) for f in user_files[user_id] if os.path.exists(f))
    summary_text = (
        f"<b>📁 File Collection Summary</b>\n\n"
        f"<blockquote>📦 Total Files: {file_count}\n💾 Total Size: {engine.format_size(total_size)}\n\n"
        f"💡 Send more files or click below</blockquote>\n\n<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )

    if user_id in pinned_messages:
        try:
            await client.edit_message_text(chat_id=chat_id, message_id=pinned_messages[user_id],
                                            text=summary_text, reply_markup=summary_buttons())
            return
        except Exception as e:
            logger.warning(f"Failed to update pinned message: {e}")
            del pinned_messages[user_id]

    try:
        msg = await client.send_message(chat_id=chat_id, text=summary_text, reply_markup=summary_buttons())
        pinned_messages[user_id] = msg.id
        try:
            await client.pin_chat_message(chat_id=chat_id, message_id=msg.id, disable_notification=True, both_sides=True)
        except Exception as e:
            logger.warning(f"Failed to pin message: {e}")
    except Exception as e:
        logger.error(f"Failed to create pinned message: {e}")


async def _download_progress(current: int, total: int, status_msg: Message):
    try:
        if int((current / total) * 100) % 10 == 0:
            await status_msg.edit_text(
                f"📥 <b>Downloading...</b>\n\n{create_progress_bar(current, total)}\n\n"
                f"📊 {engine.format_size(current)} / {engine.format_size(total)}\n\n⚡ <b>PDF & Zip Maker Toolkit Bot</b>"
            )
    except Exception:
        pass


async def _queue_file(client: RoxyBot, message: Message, local_path: str, kind_label: str):
    user_id = message.from_user.id
    user_files.setdefault(user_id, []).append(local_path)
    file_index = len(user_files[user_id]) - 1
    file_size = os.path.getsize(local_path) if os.path.exists(local_path) else 0

    await message.reply_text(
        f"✅ <b>{kind_label} added to queue!</b>\n\n"
        f"<blockquote>📦 File #{file_index + 1}\n📄 Name: <code>{os.path.basename(local_path)}</code>\n"
        f"💾 Size: {engine.format_size(file_size)}</blockquote>\n\n"
        f"<blockquote>👉 Use /create to make an archive</blockquote>\n\n"
        f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>",
        reply_markup=file_buttons(file_index),
    )
    await update_pinned_message(client, message.chat.id, user_id)


# ------------------------------------------------------------------
# Generic (non-PDF) document receiver - ZIP BOT A3, merged with C14
# ------------------------------------------------------------------
@RoxyBot.on_message(filters.document & filters.private & not_pdf_owned_document, group=2)
async def generic_document_receiver(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    await client.send_chat_action(message.chat.id, ChatAction.UPLOAD_DOCUMENT)
    status_msg = await message.reply_text("📥 <b>Downloading document...</b>")
    try:
        file_name = message.document.file_name or f"document_{message.document.file_unique_id}"
        local_path = await message.download(
            file_name=f"{DOWNLOAD_PATH}/{user_id}_{int(time.time())}_{file_name}",
            progress=_download_progress, progress_args=(status_msg,),
        )
        await status_msg.delete()
        await _queue_file(client, message, local_path, "Document")
    except Exception as e:
        logger.error(f"Document download error for user {user_id}: {e}", exc_info=True)
        await status_msg.edit_text(f"❌ <b>Error downloading document:</b> {e}")


# ------------------------------------------------------------------
# Video / Audio / Voice -> always the archive queue (no PDF equivalent)
# ------------------------------------------------------------------
@RoxyBot.on_message(filters.video & filters.private, group=2)
async def video_receiver(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    await client.send_chat_action(message.chat.id, ChatAction.UPLOAD_VIDEO)
    status_msg = await message.reply_text("📥 <b>Downloading video...</b>")
    try:
        file_name = message.video.file_name or f"video_{message.video.file_unique_id}.mp4"
        local_path = await message.download(
            file_name=f"{DOWNLOAD_PATH}/{user_id}_{int(time.time())}_{file_name}",
            progress=_download_progress, progress_args=(status_msg,),
        )
        await status_msg.delete()
        await _queue_file(client, message, local_path, "Video")
    except Exception as e:
        logger.error(f"Video download error for user {user_id}: {e}", exc_info=True)
        await status_msg.edit_text(f"❌ <b>Error downloading video:</b> {e}")


@RoxyBot.on_message(filters.audio & filters.private, group=2)
async def audio_receiver(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    status_msg = await message.reply_text("📥 <b>Downloading audio...</b>")
    try:
        file_name = message.audio.file_name or f"audio_{message.audio.file_unique_id}.mp3"
        local_path = await message.download(
            file_name=f"{DOWNLOAD_PATH}/{user_id}_{int(time.time())}_{file_name}",
            progress=_download_progress, progress_args=(status_msg,),
        )
        await status_msg.delete()
        await _queue_file(client, message, local_path, "Audio")
    except Exception as e:
        logger.error(f"Audio download error for user {user_id}: {e}", exc_info=True)
        await status_msg.edit_text(f"❌ <b>Error downloading audio:</b> {e}")


@RoxyBot.on_message(filters.voice & filters.private, group=2)
async def voice_receiver(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    status_msg = await message.reply_text("📥 <b>Downloading voice message...</b>")
    try:
        file_name = f"voice_{message.voice.file_unique_id}.ogg"
        local_path = await message.download(
            file_name=f"{DOWNLOAD_PATH}/{user_id}_{int(time.time())}_{file_name}",
            progress=_download_progress, progress_args=(status_msg,),
        )
        await status_msg.delete()
        await _queue_file(client, message, local_path, "Voice message")
    except Exception as e:
        logger.error(f"Voice download error for user {user_id}: {e}", exc_info=True)
        await status_msg.edit_text(f"❌ <b>Error downloading voice message:</b> {e}")


# ------------------------------------------------------------------
# Per-file cancel callback (ZIP BOT, Z10)
# ------------------------------------------------------------------
@RoxyBot.on_callback_query(filters.regex(r"^roxybot_cancel_file_(\d+)$"))
async def cancel_file_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    file_index = int(callback_query.data.split("_")[-1])

    if user_id not in user_files or not user_files[user_id]:
        await callback_query.answer("❌ No files in queue!", show_alert=True)
        return
    if file_index >= len(user_files[user_id]):
        await callback_query.answer("❌ File not found!", show_alert=True)
        return

    removed_file = user_files[user_id].pop(file_index)
    try:
        if os.path.exists(removed_file):
            os.remove(removed_file)
    except Exception:
        pass

    remaining = len(user_files[user_id])
    await callback_query.answer(f"✅ File removed! {remaining} file(s) remaining.")
    await callback_query.message.edit_text(f"<b>🗑️ File Removed!</b>\n\n<blockquote>Remaining files: {remaining}</blockquote>")
    await update_pinned_message(client, callback_query.message.chat.id, user_id)

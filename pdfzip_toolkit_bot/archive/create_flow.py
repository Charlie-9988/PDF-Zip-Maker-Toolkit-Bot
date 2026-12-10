# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /create archive flow (ONLY-ZIP-BOT feature A1/A2/A21)       │
# ├─────────────────────────────────────────────────────────────┤
# │  Ported from: ZIP BOT plugins/roxybot_zipcreator.py            │
# │  Changes made while porting:                                   │
# │   - uses the ONE shared archive/engine.py (rule C12) instead    │
# │     of three separate maker modules                             │
# │   - uses archive/receiver.py's shared file queue (rule C14)     │
# │     instead of its own roxybot_user_files dict                  │
# │   - uses the unified ledger.safebox database (rule C7)          │
# │   - ban check now reuses sentinel.gatepass's global ban filter  │
# │     (rule C3) instead of a private per-plugin check              │
# │   - /cancel is merged with the PDF side's /cancel (rule C1,      │
# │     see user/help_stats.py) - this module keeps ONLY the         │
# │     archive-state cleanup helper, called from there.             │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from archive.engine import engine, EncryptionType
from archive.receiver import user_files
from core.corestate import dataBASE
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

# Per-user archive-creation state. Flow:
# select_format -> waiting_name -> waiting_password_choice -> waiting_encryption -> waiting_password -> creating
user_states = {}


async def get_user_thumb(client, user_id: int) -> str:
    """Fetch the user's unified custom thumbnail (rule C6) or fall back to the default."""
    try:
        if dataBASE.MONGODB_URI:
            thumb_file_id = await db.get_thumbnail(user_id)
            if thumb_file_id:
                thumb_path = await client.download_media(thumb_file_id, file_name=f"downloads/thumb_{user_id}.jpg")
                if thumb_path:
                    return thumb_path
    except Exception as e:
        logger.error(f"Error getting user thumbnail: {e}")
    if os.path.exists("thumbnail.jpg"):
        return "thumbnail.jpg"
    return None


def clear_archive_state(user_id: int) -> int:
    """Clear this user's /create flow + file queue. Returns number of files cleared (used by /cancel)."""
    cleared = 0
    if user_id in user_states:
        del user_states[user_id]
    if user_id in user_files and user_files[user_id]:
        engine.cleanup_files(user_files[user_id])
        cleared = len(user_files[user_id])
        user_files[user_id] = []
    return cleared


@RoxyBot.on_message(filters.command("create") & filters.private)
async def create_command(client: RoxyBot, message: Message):
    """Create archive - Step 1: Select Format (ZIP BOT A1)."""
    user_id = message.from_user.id

    if user_id not in user_files or not user_files[user_id]:
        await message.reply_text(
            "❌ <b>No files found!</b>\n\n"
            "<blockquote>Please send me some files first (photos/videos/documents/audio).</blockquote>\n\n"
            "<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
        )
        return

    file_count = len(user_files[user_id])
    total_size = sum(os.path.getsize(f) for f in user_files[user_id] if os.path.exists(f))
    size_str = engine.format_size(total_size)

    user_states[user_id] = {"state": "select_format", "files": user_files[user_id].copy()}

    buttons = [[
        InlineKeyboardButton("📦 ZIP", callback_data="roxybot_fmt_zip"),
        InlineKeyboardButton("📚 TAR.GZ", callback_data="roxybot_fmt_tar"),
    ]]
    if engine.is_7z_available():
        buttons.append([InlineKeyboardButton("🗜️ 7z", callback_data="roxybot_fmt_7z")])
    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="roxybot_fmt_cancel")])

    await message.reply_text(
        f"<b>📦 Create Archive</b>\n\n"
        f"<blockquote>📁 Files: {file_count}\n💾 Total Size: {size_str}</blockquote>\n\n"
        f"<b>Step 1:</b> Select Archive Format\n\n"
        f"<blockquote>• <b>ZIP</b> - Standard, universal\n"
        f"• <b>TAR.GZ</b> - Best for Linux\n"
        f"• <b>7z</b> - Best compression</blockquote>\n\n"
        f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>",
        reply_markup=InlineKeyboardMarkup(buttons),
    )


@RoxyBot.on_callback_query(filters.regex("^roxybot_fmt_"))
async def format_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "roxybot_fmt_cancel":
        clear_archive_state(user_id)
        await callback_query.answer("❌ Cancelled!")
        await callback_query.message.edit_text("❌ <b>Operation cancelled.</b> Use /create to start again.")
        return

    if user_id not in user_states:
        await callback_query.answer("❌ Session expired! Use /create again.", show_alert=True)
        return

    fmt_map = {
        "roxybot_fmt_zip": ("zip", "ZIP", True),
        "roxybot_fmt_tar": ("tar", "TAR.GZ", False),
        "roxybot_fmt_7z": ("7z", "7z", True),
    }
    if data not in fmt_map:
        return
    fmt, format_name, supports_password = fmt_map[data]
    user_states[user_id]["format"] = fmt
    user_states[user_id]["supports_password"] = supports_password
    user_states[user_id]["state"] = "waiting_name"
    file_count = len(user_states[user_id].get("files", []))

    await callback_query.answer(f"📦 {format_name} selected!")
    await callback_query.message.edit_text(
        f"<blockquote>📦 Format: {format_name}\n📁 Files: {file_count}</blockquote>\n\n"
        f"<b>Step 2:</b> Enter a name for your archive\n\n"
        f"<blockquote>Don't include extension, e.g. <code>MyFiles</code></blockquote>\n\n"
        f"Use /cancel to cancel\n\n"
        f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )


@RoxyBot.on_message(filters.text & filters.private & filters.create(lambda _, __, m: m.from_user and m.from_user.id in user_states), group=5)
async def handle_text_input(client: RoxyBot, message: Message):
    """Handle text input based on current /create state (only fires while a state is active)."""
    user_id = message.from_user.id
    state = user_states.get(user_id, {}).get("state")
    if state == "waiting_name":
        await handle_name_input(client, message)
    elif state == "waiting_password":
        await handle_password_input(client, message)


async def handle_name_input(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    archive_name = "".join(c for c in message.text.strip() if c.isalnum() or c in (' ', '-', '_'))
    if not archive_name:
        await message.reply_text("❌ Invalid name! Please use alphanumeric characters only.")
        return

    user_states[user_id]["name"] = archive_name
    fmt = user_states[user_id].get("format", "zip")
    format_name = {"zip": "ZIP", "tar": "TAR.GZ", "7z": "7z"}.get(fmt, "ZIP")
    file_count = len(user_states[user_id].get("files", []))

    if user_states[user_id].get("supports_password"):
        user_states[user_id]["state"] = "waiting_password_choice"
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔐 Add Password", callback_data="roxybot_pwd_yes")],
            [InlineKeyboardButton("⏭️ Skip (No Password)", callback_data="roxybot_pwd_no")],
            [InlineKeyboardButton("❌ Cancel", callback_data="roxybot_pwd_cancel")],
        ])
        await message.reply_text(
            f"<blockquote>📦 Format: {format_name}\n📝 Name: <code>{archive_name}</code>\n"
            f"📁 Files: {file_count}</blockquote>\n\n<b>Step 3:</b> Add password protection?\n\n"
            f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>",
            reply_markup=keyboard,
        )
    else:
        await create_final_archive(client, message, user_id)


@RoxyBot.on_callback_query(filters.regex("^roxybot_pwd_"))
async def password_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "roxybot_pwd_cancel":
        clear_archive_state(user_id)
        await callback_query.answer("❌ Cancelled!")
        await callback_query.message.edit_text("❌ <b>Operation cancelled.</b>")
        return

    if user_id not in user_states:
        await callback_query.answer("❌ Session expired!", show_alert=True)
        return

    if data == "roxybot_pwd_no":
        await callback_query.answer("⏭️ Creating without password...")
        await callback_query.message.edit_text("📦 <b>Creating archive...</b>")
        await create_final_archive(client, callback_query.message, user_id)
    elif data == "roxybot_pwd_yes":
        fmt = user_states[user_id].get("format", "zip")
        if fmt == "zip":
            user_states[user_id]["state"] = "waiting_encryption"
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🔒 AES-256 (Most Secure)", callback_data="roxybot_enc_aes256")],
                [InlineKeyboardButton("🔐 AES-128 (Fast)", callback_data="roxybot_enc_aes128")],
                [InlineKeyboardButton("🔑 ZipCrypto (Compatible)", callback_data="roxybot_enc_zipcrypto")],
                [InlineKeyboardButton("❌ Cancel", callback_data="roxybot_enc_cancel")],
            ])
            await callback_query.answer("🔒 Select encryption!")
            await callback_query.message.edit_text("<b>Select Encryption Type:</b>", reply_markup=keyboard)
        else:
            user_states[user_id]["state"] = "waiting_password"
            await callback_query.answer("🔐 Enter password!")
            await callback_query.message.edit_text(
                "<b>Enter your password:</b>\n\n<blockquote>Minimum 4 characters.</blockquote>\n\nUse /cancel to cancel"
            )


@RoxyBot.on_callback_query(filters.regex("^roxybot_enc_"))
async def encryption_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "roxybot_enc_cancel":
        clear_archive_state(user_id)
        await callback_query.answer("❌ Cancelled!")
        await callback_query.message.edit_text("❌ <b>Operation cancelled.</b>")
        return

    if user_id not in user_states:
        await callback_query.answer("❌ Session expired!", show_alert=True)
        return

    enc_map = {
        "roxybot_enc_aes256": (EncryptionType.AES_256, "AES-256"),
        "roxybot_enc_aes128": (EncryptionType.AES_128, "AES-128"),
        "roxybot_enc_zipcrypto": (EncryptionType.ZIPCRYPTO, "ZipCrypto"),
    }
    if data not in enc_map:
        return
    enc, enc_name = enc_map[data]
    user_states[user_id]["encryption"] = enc
    user_states[user_id]["state"] = "waiting_password"
    await callback_query.answer(f"🔒 {enc_name} selected!")
    await callback_query.message.edit_text(
        f"<blockquote>🔒 Encryption: {enc_name}</blockquote>\n\n<b>Enter your password:</b>\n\n"
        f"<blockquote>Minimum 4 characters.</blockquote>\n\nUse /cancel to cancel"
    )


async def handle_password_input(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    password = message.text.strip()
    if len(password) < 4:
        await message.reply_text("❌ Password too short! Minimum 4 characters.")
        return
    user_states[user_id]["password"] = password
    await create_final_archive(client, message, user_id)


async def create_final_archive(client: RoxyBot, message: Message, user_id: int):
    if user_id not in user_states:
        return
    state_data = user_states[user_id]
    files = state_data.get("files", [])
    archive_name = state_data.get("name", "Archive")
    archive_format = state_data.get("format", "zip")
    password = state_data.get("password")
    encryption = state_data.get("encryption", EncryptionType.AES_256)
    del user_states[user_id]

    format_display = {"zip": "ZIP", "tar": "TAR.GZ", "7z": "7z"}.get(archive_format, "ZIP")
    ext = {"zip": ".zip", "tar": ".tar.gz", "7z": ".7z"}.get(archive_format, ".zip")

    status_msg = await message.reply_text(
        f"📦 <b>Creating {format_display} Archive...</b>\n\n"
        f"<blockquote>📝 Name: <code>{archive_name}{ext}</code>\n📁 Files: {len(files)}\n"
        f"🔐 Encrypted: {'Yes' if password else 'No'}</blockquote>\n\n⏳ Please wait..."
    )

    try:
        archive_path = await engine.create_archive(archive_format, files, archive_name, password, encryption)
        archive_size = engine.get_archive_size(archive_path)
        size_str = engine.format_size(archive_size)

        await status_msg.edit_text(f"📤 <b>Uploading {format_display}...</b>\n\n<blockquote>📊 Size: {size_str}</blockquote>")

        thumb_path = await get_user_thumb(client, user_id)
        caption = (
            f"✅ <b>{format_display} Created Successfully!</b>\n\n"
            f"<blockquote>📝 Name: <code>{archive_name}{ext}</code>\n📦 Files: {len(files)}\n"
            f"📊 Size: {size_str}</blockquote>\n\n<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
        )
        if password:
            caption = (
                f"🔐 <b>Encrypted {format_display} Created!</b>\n\n"
                f"<blockquote>📝 Name: <code>{archive_name}{ext}</code>\n📦 Files: {len(files)}\n"
                f"📊 Size: {size_str}</blockquote>\n\n<blockquote>⚠️ Password protected! Keep your password safe.</blockquote>\n\n"
                f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
            )

        await message.reply_document(document=archive_path, thumb=thumb_path, caption=caption)

        try:
            from core.nexus import images
            art = images.ARCHIVE_SUCCESS_STICKER
            if art:
                if art.startswith("CAAC"):
                    await message.reply_sticker(sticker=art)
                else:
                    await message.reply_photo(photo=art)
        except Exception:
            pass

        if dataBASE.MONGODB_URI:
            await db.increment_zip_count(user_id)

        engine.cleanup_files(files)
        if user_id in user_files:
            user_files[user_id] = []

        await status_msg.delete()
        logger.info(f"Archive created for user {user_id}: {archive_name}{ext}")

    except Exception as e:
        logger.error(f"Archive creation error: {e}", exc_info=True)
        await status_msg.edit_text(f"❌ <b>Error:</b> {str(e)}")
        if user_id in user_states:
            del user_states[user_id]

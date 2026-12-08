# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /files - queue management (ONLY-ZIP-BOT feature A6)         │
# ├─────────────────────────────────────────────────────────────┤
# │  Ported from: ZIP BOT plugins/roxybot_fileslist.py             │
# │  Changes: uses archive.receiver.user_files (shared queue,      │
# │  rule C14) and archive.engine (shared formatter, rule C12)     │
# │  instead of private per-plugin copies.                         │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from archive.receiver import user_files
from archive.engine import engine
from tracer import logger


def get_file_info(file_path: str) -> dict:
    try:
        basename = os.path.basename(file_path)
        parts = basename.split("_", 2)
        display_name = parts[2] if len(parts) >= 3 else basename
        size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
        ext = os.path.splitext(display_name)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp']:
            file_type = "📸 Photo"
        elif ext in ['.mp4', '.mkv', '.avi', '.mov', '.webm']:
            file_type = "🎥 Video"
        elif ext in ['.mp3', '.flac', '.wav', '.ogg', '.m4a']:
            file_type = "🎵 Audio"
        elif ext in ['.pdf']:
            file_type = "📄 PDF"
        elif ext in ['.zip', '.rar', '.7z', '.tar']:
            file_type = "📦 Archive"
        else:
            file_type = "📁 Document"
        return {
            "name": display_name[:30] + "..." if len(display_name) > 30 else display_name,
            "size": engine.format_size(size),
            "type": file_type,
            "full_path": file_path,
        }
    except Exception:
        return {"name": os.path.basename(file_path), "size": "Unknown", "type": "📁 File", "full_path": file_path}


def _render_queue_text(user_id: int) -> str:
    files = user_files[user_id]
    file_count = len(files)
    total_size = sum(os.path.getsize(f) for f in files if os.path.exists(f))
    text = f"<b>📁 Your File Queue</b>\n\n<blockquote>📊 Total Files: {file_count}\n💾 Total Size: {engine.format_size(total_size)}\n\n"
    display_files = files[-10:] if len(files) > 10 else files
    if len(files) > 10:
        text += f"(Showing last 10 of {file_count} files)\n\n"
    for i, file_path in enumerate(display_files, 1):
        info = get_file_info(file_path)
        text += f"{i}. {info['type']} <code>{info['name']}</code>\n   💾 {info['size']}\n\n"
    text += "</blockquote>\n\n<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    return text


def _queue_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📦 Create Archive", callback_data="roxybot_quick_create")],
        [InlineKeyboardButton("❌ Remove Last", callback_data="roxybot_remove_last"),
         InlineKeyboardButton("🗑️ Clear All", callback_data="roxybot_clear_all")],
        [InlineKeyboardButton("🔄 Refresh", callback_data="roxybot_refresh_files")],
    ])


@RoxyBot.on_message(filters.command("files") & filters.private)
async def files_command(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    if user_id not in user_files or not user_files[user_id]:
        await message.reply_text(
            "<b>📁 Your File Queue</b>\n\n"
            "<blockquote>❌ No files in queue!\n\nSend me photos, videos, documents, audio, or voice "
            "messages to get started.</blockquote>\n\n<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
        )
        return
    await message.reply_text(_render_queue_text(user_id), reply_markup=_queue_keyboard())


@RoxyBot.on_callback_query(filters.regex("^roxybot_remove_last$"))
async def remove_last_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    if user_id not in user_files or not user_files[user_id]:
        await callback_query.answer("❌ No files to remove!", show_alert=True)
        return
    removed_file = user_files[user_id].pop()
    try:
        if os.path.exists(removed_file):
            os.remove(removed_file)
    except Exception:
        pass
    remaining = len(user_files[user_id])
    await callback_query.answer(f"✅ Removed last file! {remaining} file(s) remaining.")
    if remaining > 0:
        await callback_query.message.edit_text(_render_queue_text(user_id), reply_markup=_queue_keyboard())
    else:
        await callback_query.message.edit_text("<b>📁 Your File Queue</b>\n\n<blockquote>✅ All files removed!</blockquote>")


@RoxyBot.on_callback_query(filters.regex("^roxybot_clear_all$"))
async def clear_all_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    if user_id not in user_files or not user_files[user_id]:
        await callback_query.answer("❌ No files to clear!", show_alert=True)
        return
    file_count = len(user_files[user_id])
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ Yes, Clear All", callback_data="roxybot_confirm_clear"),
        InlineKeyboardButton("❌ Cancel", callback_data="roxybot_cancel_clear"),
    ]])
    await callback_query.answer("⚠️ Confirm deletion?")
    await callback_query.message.edit_text(
        f"<b>⚠️ Confirm Deletion</b>\n\n<blockquote>You are about to delete <b>{file_count}</b> file(s). "
        f"This cannot be undone!</blockquote>", reply_markup=keyboard,
    )


@RoxyBot.on_callback_query(filters.regex("^roxybot_confirm_clear$"))
async def confirm_clear_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    if user_id not in user_files or not user_files[user_id]:
        await callback_query.answer("❌ No files to clear!", show_alert=True)
        return
    file_count = len(user_files[user_id])
    for file_path in user_files[user_id]:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass
    user_files[user_id] = []
    await callback_query.answer(f"🗑️ Cleared {file_count} files!")
    await callback_query.message.edit_text(f"<b>📁 Your File Queue</b>\n\n<blockquote>🗑️ Cleared {file_count} file(s)!</blockquote>")


@RoxyBot.on_callback_query(filters.regex("^roxybot_cancel_clear$"))
async def cancel_clear_callback(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer("✅ Cancelled!")
    user_id = callback_query.from_user.id
    if user_id in user_files and user_files[user_id]:
        await callback_query.message.edit_text(_render_queue_text(user_id), reply_markup=_queue_keyboard())


@RoxyBot.on_callback_query(filters.regex("^roxybot_refresh_files$"))
async def refresh_files_callback(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer("🔄 Refreshing...")
    user_id = callback_query.from_user.id
    if user_id in user_files and user_files[user_id]:
        await callback_query.message.edit_text(_render_queue_text(user_id), reply_markup=_queue_keyboard())
    else:
        await callback_query.message.edit_text("<b>📁 Your File Queue</b>\n\n<blockquote>❌ No files in queue!</blockquote>")


@RoxyBot.on_callback_query(filters.regex("^roxybot_quick_create$"))
async def quick_create_callback(client: RoxyBot, callback_query: CallbackQuery):
    await callback_query.answer("💡 Use /create command!")
    await callback_query.message.reply_text(
        "<b>📦 Create Archive</b>\n\n<blockquote>Use the /create command to name your archive, "
        "add a password (optional), and choose the encryption type.</blockquote>"
    )

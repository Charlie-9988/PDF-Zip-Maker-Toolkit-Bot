# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /share /mylinks - share links (ONLY-ZIP-BOT feature A10)    │
# ├─────────────────────────────────────────────────────────────┤
# │  Ported from: ZIP BOT plugins/roxybot_sharelinks.py (relocated │
# │  into archive/, callback prefixes "roxybot_share_" /           │
# │  "roxybot_dellink_" kept unchanged). The deep-link "dl_" start  │
# │  parameter is handled from user/start.py (rule C1), which      │
# │  calls handle_share_download() below.                          │
# │  NOTE (Phase 2): this is also the system that /unzip's "Make    │
# │  shareable links" extra action (rule N5) will reuse - do not    │
# │  build a second share-link implementation.                      │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import secrets
from datetime import datetime, timedelta
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from archive.engine import engine
from tracer import logger

shared_links = {}  # {link_id: {...}}  (also holds temp_<user_id> staging entries)

LINK_EXPIRY_OPTIONS = {"1h": 1, "6h": 6, "12h": 12, "24h": 24, "48h": 48, "7d": 168}


def generate_link_id(length: int = 12) -> str:
    return secrets.token_urlsafe(length)[:length]


def cleanup_expired_links() -> int:
    now = datetime.now()
    expired = [lid for lid, data in shared_links.items() if isinstance(data, dict) and "expires" in data and data["expires"] < now]
    for lid in expired:
        del shared_links[lid]
    return len(expired)


@RoxyBot.on_message(filters.command("share") & filters.private)
async def share_command(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    if not message.reply_to_message:
        await message.reply_text(
            "🔗 <b>Share Link</b>\n\n<b>Usage:</b> reply to a file with /share\n\n"
            "This creates a temporary download link you can share with others."
        )
        return

    reply_msg = message.reply_to_message
    file_id, file_name, file_size = None, "File", 0
    if reply_msg.document:
        file_id, file_name, file_size = reply_msg.document.file_id, reply_msg.document.file_name or "Document", reply_msg.document.file_size
    elif reply_msg.video:
        file_id, file_name, file_size = reply_msg.video.file_id, reply_msg.video.file_name or "Video", reply_msg.video.file_size
    elif reply_msg.audio:
        file_id, file_name, file_size = reply_msg.audio.file_id, reply_msg.audio.file_name or "Audio", reply_msg.audio.file_size
    elif reply_msg.photo:
        file_id, file_name, file_size = reply_msg.photo.file_id, "Photo.jpg", reply_msg.photo.file_size
    elif reply_msg.voice:
        file_id, file_name, file_size = reply_msg.voice.file_id, "Voice.ogg", reply_msg.voice.file_size

    if not file_id:
        await message.reply_text("❌ No file found! Please reply to a document/video/audio/photo.")
        return

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("1 Hour", callback_data=f"roxybot_share_1h_{file_id[:50]}"),
         InlineKeyboardButton("6 Hours", callback_data=f"roxybot_share_6h_{file_id[:50]}")],
        [InlineKeyboardButton("12 Hours", callback_data=f"roxybot_share_12h_{file_id[:50]}"),
         InlineKeyboardButton("24 Hours", callback_data=f"roxybot_share_24h_{file_id[:50]}")],
        [InlineKeyboardButton("48 Hours", callback_data=f"roxybot_share_48h_{file_id[:50]}"),
         InlineKeyboardButton("7 Days", callback_data=f"roxybot_share_7d_{file_id[:50]}")],
        [InlineKeyboardButton("❌ Cancel", callback_data="roxybot_share_cancel")],
    ])

    shared_links[f"temp_{user_id}"] = {"file_id": file_id, "file_name": file_name, "file_size": file_size, "message_id": reply_msg.id}
    await message.reply_text(
        f"🔗 <b>Create Share Link</b>\n\n📁 File: <code>{file_name}</code>\n"
        f"📊 Size: {engine.format_size(file_size)}\n\n⏱ Select link expiry time:",
        reply_markup=keyboard,
    )


@RoxyBot.on_callback_query(filters.regex("^roxybot_share_"))
async def share_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "roxybot_share_cancel":
        shared_links.pop(f"temp_{user_id}", None)
        await callback_query.answer("❌ Cancelled!")
        await callback_query.message.edit_text("❌ <b>Share link cancelled</b>")
        return

    parts = data.split("_")
    if len(parts) < 3:
        return
    expiry_key = parts[2]
    if expiry_key not in LINK_EXPIRY_OPTIONS:
        await callback_query.answer("❌ Invalid option!", show_alert=True)
        return

    temp_key = f"temp_{user_id}"
    if temp_key not in shared_links:
        await callback_query.answer("❌ Session expired! Use /share again.", show_alert=True)
        return

    file_info = shared_links.pop(temp_key)
    link_id = generate_link_id()
    expiry_hours = LINK_EXPIRY_OPTIONS[expiry_key]
    expires_at = datetime.now() + timedelta(hours=expiry_hours)

    shared_links[link_id] = {
        "file_id": file_info["file_id"], "file_name": file_info["file_name"], "file_size": file_info["file_size"],
        "user_id": user_id, "expires": expires_at, "downloads": 0, "max_downloads": 100, "created": datetime.now(),
    }

    bot_me = await client.get_me()
    share_link = f"https://t.me/{bot_me.username}?start=dl_{link_id}"
    expiry_display = f"{expiry_hours} hour(s)" if expiry_hours < 24 else f"{expiry_hours // 24} day(s)"

    await callback_query.answer("✅ Link created!")
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 Copy Link", url=share_link)],
        [InlineKeyboardButton("🗑️ Delete Link", callback_data=f"roxybot_dellink_{link_id}")],
    ])
    await callback_query.message.edit_text(
        f"✅ <b>Share Link Created!</b>\n\n📁 File: <code>{file_info['file_name']}</code>\n"
        f"📊 Size: {engine.format_size(file_info['file_size'])}\n\n🔗 Link:\n<code>{share_link}</code>\n\n"
        f"⏱ Expires in: {expiry_display}\n📅 Expires at: {expires_at.strftime('%Y-%m-%d %H:%M')}",
        reply_markup=keyboard,
    )
    logger.info(f"Created share link {link_id} for user {user_id}, expires in {expiry_hours}h")


@RoxyBot.on_callback_query(filters.regex("^roxybot_dellink_"))
async def delete_link_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    link_id = callback_query.data.replace("roxybot_dellink_", "")
    if link_id in shared_links:
        if shared_links[link_id].get("user_id") != user_id:
            await callback_query.answer("❌ You can only delete your own links!", show_alert=True)
            return
        del shared_links[link_id]
        await callback_query.answer("✅ Link deleted!")
        await callback_query.message.edit_text("🗑️ <b>Share link deleted.</b> The link is no longer active.")
    else:
        await callback_query.answer("❌ Link not found or expired!", show_alert=True)


@RoxyBot.on_message(filters.command("mylinks") & filters.private)
async def mylinks_command(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    cleanup_expired_links()
    user_links = {lid: data for lid, data in shared_links.items() if isinstance(data, dict) and data.get("user_id") == user_id}
    if not user_links:
        await message.reply_text("🔗 <b>My Share Links</b>\n\n❌ No active share links! Use /share to create one.")
        return
    bot_me = await client.get_me()
    text = f"🔗 <b>My Active Share Links</b>\n\n📊 Total: {len(user_links)}\n\n"
    for i, (link_id, data) in enumerate(user_links.items(), 1):
        hours_left = int((data["expires"] - datetime.now()).total_seconds() / 3600)
        text += (f"{i}. 📁 <code>{data['file_name'][:20]}</code>\n   ⏱ Expires in: {hours_left}h\n"
                 f"   📥 Downloads: {data['downloads']}\n   🔗 <code>t.me/{bot_me.username}?start=dl_{link_id}</code>\n\n")
    await message.reply_text(text)


async def handle_share_download(client: RoxyBot, message: Message, link_id: str):
    """Called from user/start.py when a user opens a dl_<link_id> deep link (rule C1)."""
    user_id = message.from_user.id
    cleanup_expired_links()
    if link_id not in shared_links:
        await message.reply_text("❌ <b>Link Not Found!</b> This link may have expired or been deleted.")
        return
    link_data = shared_links[link_id]
    if datetime.now() > link_data["expires"]:
        del shared_links[link_id]
        await message.reply_text("❌ <b>Link Expired!</b>")
        return
    if link_data["downloads"] >= link_data["max_downloads"]:
        await message.reply_text("❌ <b>Download Limit Reached!</b>")
        return

    status_msg = await message.reply_text(f"📥 <b>Preparing download...</b>\n\n📁 <code>{link_data['file_name']}</code>")
    try:
        await client.send_document(
            chat_id=user_id, document=link_data["file_id"],
            caption=(f"📁 <b>{link_data['file_name']}</b>\n\n📊 Size: {engine.format_size(link_data['file_size'])}\n\n"
                     f"⚡ Shared via <b>PDF & Zip Maker Toolkit Bot</b>"),
        )
        shared_links[link_id]["downloads"] += 1
        await status_msg.delete()
    except Exception as e:
        logger.error(f"Error sending shared file: {e}")
        await status_msg.edit_text(f"❌ <b>Error sending file!</b>\n\n{e}")

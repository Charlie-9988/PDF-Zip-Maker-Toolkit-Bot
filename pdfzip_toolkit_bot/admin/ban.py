# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /ban /unban - unified ban system (rule C3)                  │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: ZIP BOT plugins/roxybot_ban.py (richer ban model:   │
# │  reason + banned_by + ban_info) + PDF BOT dispatch/operator.py │
# │  (/ban /unban commands wired into the gatepass global filter). │
# │  Kept: ZIP BOT's DB fields (reason, banned_by) via the unified │
# │  ledger.safebox.ban_user()/unban_user()/get_ban_info(); the    │
# │  actual global block on every incoming message is enforced by │
# │  sentinel.gatepass.banned_user (ONE filter, runs first).       │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from datetime import datetime
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message
from core.nexus import dm
from core.corestate import dataBASE, BANNED_USR_DB
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db


@RoxyBot.on_message(filters.command("ban") & filters.user(dm.ADMINS) & filters.private, group=0)
async def ban_command(client: RoxyBot, message: Message):
    """/ban <user_id> [reason] - admin only (rule C3)."""
    admin_id = message.from_user.id
    parts = message.text.split(maxsplit=2)
    if len(parts) < 2:
        await message.reply_text(
            "⚠️ <b>Usage:</b> <code>/ban &lt;user_id&gt; [reason]</code>\n\n"
            "Examples:\n<code>/ban 123456789</code>\n<code>/ban 123456789 Spamming</code>"
        )
        return
    try:
        target_user_id = int(parts[1])
    except ValueError:
        await message.reply_text("❌ Invalid user ID! Please provide a valid numeric user ID.")
        return

    if target_user_id in dm.ADMINS:
        await message.reply_text("❌ Cannot ban an admin.")
        return

    if dataBASE.MONGODB_URI:
        already = await db.is_banned(target_user_id)
        if already:
            await message.reply_text(f"⚠️ User <code>{target_user_id}</code> is already banned.")
            return
        reason = parts[2] if len(parts) > 2 else "No reason provided"
        await db.ban_user(target_user_id, admin_id, reason)
        if target_user_id not in BANNED_USR_DB:
            BANNED_USR_DB.append(target_user_id)
        await message.reply_text(
            f"🚫 <b>User Banned!</b>\n\n"
            f"<blockquote>🆔 User ID: <code>{target_user_id}</code>\n📝 Reason: {reason}\n"
            f"👮 Banned by: <code>{admin_id}</code>\n📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</blockquote>"
        )
        logger.info(f"User {target_user_id} banned by admin {admin_id}")
    else:
        await message.reply_text("❌ Database not configured - cannot persist bans.")


@RoxyBot.on_message(filters.command("unban") & filters.user(dm.ADMINS) & filters.private, group=0)
async def unban_command(client: RoxyBot, message: Message):
    """/unban <user_id> - admin only (rule C3)."""
    admin_id = message.from_user.id
    parts = message.text.split()
    if len(parts) < 2:
        await message.reply_text("⚠️ <b>Usage:</b> <code>/unban &lt;user_id&gt;</code>")
        return
    try:
        target_user_id = int(parts[1])
    except ValueError:
        await message.reply_text("❌ Invalid user ID!")
        return

    if dataBASE.MONGODB_URI:
        is_banned = await db.is_banned(target_user_id)
        if not is_banned:
            await message.reply_text(f"⚠️ User <code>{target_user_id}</code> is not banned.")
            return
        await db.unban_user(target_user_id)
        if target_user_id in BANNED_USR_DB:
            BANNED_USR_DB.remove(target_user_id)
        await message.reply_text(
            f"✅ <b>User Unbanned!</b>\n\n"
            f"<blockquote>🆔 User ID: <code>{target_user_id}</code>\n👮 Unbanned by: <code>{admin_id}</code>\n"
            f"📅 Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</blockquote>"
        )
        logger.info(f"User {target_user_id} unbanned by admin {admin_id}")
    else:
        await message.reply_text("❌ Database not configured.")

# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Admin dashboard - unified (rule C4)                         │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: ZIP BOT plugins/roxybot_dashboard.py               │
# │  (/dashboard /admin /panel, Stats/Users/Broadcast/Server/     │
# │  Refresh buttons) + PDF BOT dispatch/operator.py's /report     │
# │  (DB + disk usage), /set (re-register commands) and /stop     │
# │  (toggle bot on/off). All aliases are kept; ALL admin surface  │
# │  area now lives in ONE module. Phase 2 adds the /unzip global  │
# │  extraction counters to the Detailed Stats view (rule N8).     │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import asyncio
import os
import shutil
from datetime import datetime
import psutil
from pyrogram import Client as RoxyBot, filters, enums
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

from core.nexus import settings, dm
from core.corestate import dataBASE, ping_list
from sentinel import set_bot_commands
from archive.engine import engine
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

BOT_START_TIME = datetime.now()


def format_uptime(seconds: float) -> str:
    days = int(seconds // 86400)
    hours = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    return " ".join(parts) if parts else "< 1m"


async def _dashboard_text() -> str:
    total_users = await db.total_users_count() if dataBASE.MONGODB_URI else 0
    total_chats = await db.total_chat_count() if dataBASE.MONGODB_URI else 0
    try:
        cpu_percent = psutil.cpu_percent(interval=0.5)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        memory_used, memory_total = engine.format_size(memory.used), engine.format_size(memory.total)
        disk_used, disk_total = engine.format_size(disk.used), engine.format_size(disk.total)
        mem_pct, disk_pct = memory.percent, disk.percent
    except Exception:
        cpu_percent = 0
        memory_used = memory_total = disk_used = disk_total = "N/A"
        mem_pct = disk_pct = 0

    uptime_str = format_uptime((datetime.now() - BOT_START_TIME).total_seconds())
    return (
        f"📊 <b>Admin Dashboard</b>\n\n"
        f"<blockquote>👥 Total Users: <b>{total_users}</b>\n👥 Total Groups: <b>{total_chats}</b>\n"
        f"⏱ Uptime: <b>{uptime_str}</b>\n📅 Started: {BOT_START_TIME.strftime('%Y-%m-%d %H:%M')}</blockquote>\n\n"
        f"<blockquote>🔧 CPU: <b>{cpu_percent}%</b>\n🧠 RAM: <b>{memory_used}</b> / {memory_total} ({mem_pct}%)\n"
        f"💾 Disk: <b>{disk_used}</b> / {disk_total} ({disk_pct}%)</blockquote>\n\n"
        f"<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )


def _dashboard_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📈 Detailed Stats", callback_data="roxybot_dash_stats"),
         InlineKeyboardButton("👥 User List", callback_data="roxybot_dash_users")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="roxybot_dash_broadcast"),
         InlineKeyboardButton("🔄 Refresh", callback_data="roxybot_dash_refresh")],
        [InlineKeyboardButton("⚙️ Server Info", callback_data="roxybot_dash_server")],
    ])


@RoxyBot.on_message(filters.command(["dashboard", "admin", "panel", "report"]) & filters.user(dm.ADMINS) & filters.private, group=0)
async def dashboard_command(client: RoxyBot, message: Message):
    """/dashboard /admin /panel /report - ONE admin dashboard (rule C4)."""
    status_msg = await message.reply_text("📊 <b>Loading dashboard...</b>")
    await status_msg.edit_text(await _dashboard_text(), reply_markup=_dashboard_keyboard())


@RoxyBot.on_callback_query(filters.regex("^roxybot_dash_"))
async def dashboard_callback(client: RoxyBot, callback_query: CallbackQuery):
    if callback_query.from_user.id not in dm.ADMINS:
        await callback_query.answer("❌ Admin only!", show_alert=True)
        return
    data = callback_query.data

    if data == "roxybot_dash_open":
        # "🛠 Dashboard" button on the /start home menu: open the dashboard
        # by running the real /dashboard handler on the tapped message.
        return await dashboard_command(client, callback_query.message)

    if data == "roxybot_dash_refresh":
        await callback_query.answer("🔄 Refreshing...")
        await callback_query.message.edit_text(await _dashboard_text(), reply_markup=_dashboard_keyboard())

    elif data == "roxybot_dash_stats":
        await callback_query.answer("📈 Loading stats...")
        total_users = await db.total_users_count() if dataBASE.MONGODB_URI else 0
        db_size = await db.get_db_size() if dataBASE.MONGODB_URI else 0
        unzip_stats = await db.get_global_extraction_stats() if dataBASE.MONGODB_URI else {
            "extractions": 0, "files_extracted": 0, "bytes_extracted": 0,
        }
        text = (
            f"📈 <b>Detailed Statistics</b>\n\n"
            f"<blockquote>👥 Users: {total_users}\n🗄 DB size: {engine.format_size(db_size)}</blockquote>\n\n"
            f"<blockquote>🗜 <b>/unzip (Phase 2, rule N8)</b>\n"
            f"Extractions: {unzip_stats['extractions']}\n"
            f"Files extracted: {unzip_stats['files_extracted']}\n"
            f"Bytes extracted: {engine.format_size(unzip_stats['bytes_extracted'])}</blockquote>"
        )
        await callback_query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="roxybot_dash_refresh")]]))

    elif data == "roxybot_dash_users":
        await callback_query.answer("👥 Loading users...")
        total_users = await db.total_users_count() if dataBASE.MONGODB_URI else 0
        await callback_query.message.edit_text(
            f"👥 <b>User List</b>\n\n<blockquote>Total registered users: {total_users}</blockquote>",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="roxybot_dash_refresh")]]),
        )

    elif data == "roxybot_dash_broadcast":
        await callback_query.answer("📢 Use /cast or /send!")
        await callback_query.message.reply_text(
            "📢 <b>Broadcast</b>\n\nTo send a message to all users:\n1. Send a message\n2. Reply to it with /cast (quick) or /send (full menu)"
        )

    elif data == "roxybot_dash_server":
        await callback_query.answer("⚙ Loading...")
        total, used, free = shutil.disk_usage(".")
        used_p = (used / total) * 100
        text = (
            f"⚙ <b>Server Info</b>\n\n"
            f"<blockquote>💽 Disk: {used_p:.1f}% used\nTotal: {total / (1024**3):.1f} GB\n"
            f"Used: {used / (1024**3):.1f} GB\nFree: {free / (1024**3):.1f} GB</blockquote>"
        )
        await callback_query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="roxybot_dash_refresh")]]))


@RoxyBot.on_message(filters.command("stop") & filters.user(dm.ADMINS) & filters.private, group=0)
async def stop_bot_toggle(bot_client: RoxyBot, message: Message):
    """/stop - toggle bot on/off (PDF BOT B13)."""
    from admin.broadcast import BROADCAST
    if message.text == "/stop" and BROADCAST:
        return await message.reply("Currently broadcasting something, please wait.", quote=True)
    settings.STOP_BOT = not settings.STOP_BOT
    reply = "Bot stopped." if settings.STOP_BOT else "Bot started."
    await message.reply(reply, quote=True)
    if not settings.STOP_BOT:
        for user in ping_list:
            try:
                await bot_client.send_message(chat_id=user, text="💡")
            except Exception:
                pass
        # one-shot: everyone who asked to be pinged has now been notified
        ping_list.clear()


@RoxyBot.on_message(filters.command("set") & filters.user(dm.ADMINS) & filters.private, group=0)
async def set_commands_admin(bot_client: RoxyBot, message: Message):
    """/set - re-register bot menu commands (PDF BOT B13 / rule C17)."""
    try:
        await message.reply_chat_action(enums.ChatAction.TYPING)
        processing_msg = await message.reply("⚙ Registering bot commands...", quote=True)
        await set_bot_commands(bot_client)
        await processing_msg.edit("✅ Commands configured successfully for all users and admins.")
    except Exception as error:
        logger.error(f"Error in set_commands_admin: {error}")
        await message.reply(f"❌ Error setting commands: {error}", quote=True)


@RoxyBot.on_callback_query(filters.regex(r"^log$"))
async def refresh_log_callback(bot_client: RoxyBot, callbackQuery: CallbackQuery):
    """'♻️ refresh log ♻️' button on the startup log document posted to
    LOG_CHANNEL (see __main__.py). Telegram cannot replace a document's
    file in place, so refresh = post a fresh copy of the log file.
    Previously this callback had no handler at all (dead button)."""
    try:
        if callbackQuery.from_user.id not in dm.ADMINS:
            return await callbackQuery.answer("🧡")
        from core.ledger import log
        if not (log.LOG_FILE and str(log.LOG_FILE).endswith(".log")):
            return await callbackQuery.answer("No log file configured.")
        await callbackQuery.answer("♻️ Sending the latest log…")
        return await callbackQuery.message.reply_document(
            document=f"./{log.LOG_FILE}",
            caption=f"♻️ Latest log · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} UTC",
        )
    except Exception as error:
        logger.error(f"Error in refresh_log_callback: {error}")
        try:
            await callbackQuery.answer("⚠️ Could not load the log file.")
        except Exception:
            pass

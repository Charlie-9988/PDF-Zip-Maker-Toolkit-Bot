# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │        Unified bot-menu command vault (rule C17)              │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT sentinel/cmdvault.py (CommandVault) +      │
# │            ZIP BOT setup_commands.py                          │
# │  Phase 2: /unzip added (rule N8).                              │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

from pyrogram.types import BotCommand, BotCommandScopeAllPrivateChats, BotCommandScopeChat
from core.nexus import dm
from tracer import logger


class CommandVault:
    @staticmethod
    async def set_bot_commands(client):
        user_commands = [
            BotCommand("start", "🚀 Start the bot"),
            BotCommand("help", "❓ How to use the bot"),
            BotCommand("lang", "🌐 Change interface language"),
            BotCommand("cancel", "❌ Cancel current operation (alias: /refresh /clear /reset)"),
            BotCommand("delete", "🗑 Clear images-to-PDF queue"),
            BotCommand("create", "📦 Create a ZIP / TAR / 7z archive"),
            BotCommand("unzip", "🗜 Extract any archive (ZIP/7z/RAR/TAR/...)"),
            BotCommand("files", "📁 View your file queue"),
            BotCommand("folder", "📂 Toggle folder-structure mode"),
            BotCommand("rename", "✏️ Set a default rename pattern"),
            BotCommand("addthumb", "🖼 Add a custom thumbnail"),
            BotCommand("delthumb", "🗑 Delete your custom thumbnail"),
            BotCommand("viewthumb", "👁 View your custom thumbnail"),
            BotCommand("share", "🔗 Create an expiring share link"),
            BotCommand("mylinks", "📋 List your active share links"),
            BotCommand("unzippwds", "🔐 Manage your saved /unzip passwords"),
            BotCommand("txt2pdf", "📝 Convert text to PDF"),
            BotCommand("hd", "🖼 High quality photo processing"),
            BotCommand("beta", "🔰 Become a beta user"),
            BotCommand("donate", "☕ Support the bot with Stars"),
            BotCommand("analyse", "🔍 Analyse a document (groups)"),
            BotCommand("stats", "📊 Bot statistics"),
            BotCommand("id", "🆔 Your user & chat IDs"),
            BotCommand("ping", "🏓 Latency, uptime & version"),
            BotCommand("pdfinfo", "ℹ️ PDF details (reply to a PDF)"),
        ]

        admin_commands = user_commands + [
            BotCommand("dashboard", "🛠 Admin dashboard (alias: /admin /panel /report)"),
            BotCommand("cast", "📢 Broadcast message to all users (alias: /send)"),
            BotCommand("ban", "🚫 Ban a user"),
            BotCommand("unban", "✅ Unban a user"),
            BotCommand("stop", "⏹ Stop/Start the bot"),
            BotCommand("set", "⚙ Re-register bot commands"),
        ]

        try:
            await client.set_bot_commands(commands=user_commands, scope=BotCommandScopeAllPrivateChats())
            logger.info("✅ User commands registered")

            for admin_id in dm.ADMINS:
                try:
                    await client.set_bot_commands(commands=admin_commands, scope=BotCommandScopeChat(chat_id=admin_id))
                    logger.info(f"✅ Admin commands registered for {admin_id}")
                except Exception as e:
                    logger.warning(f"⚠️ Could not set admin commands for {admin_id}: {e}")
        except Exception as e:
            logger.error(f"❌ Error in CommandVault: {e}")
            raise e


async def set_bot_commands(client):
    await CommandVault.set_bot_commands(client)

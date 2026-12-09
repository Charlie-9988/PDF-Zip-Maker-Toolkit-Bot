# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Single unified entry point                                   │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT ROXYBASICNEEDBOT/__main__.py (Kurigram       │
# │  client bootstrap, plugin autoload, patches) + ZIP BOT bot.py   │
# │  (Flask keep-alive thread, setup_commands). There is ONE        │
# │  Client instance (rule G): "PdfZipToolkitBotApp".               │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                             │
# └─────────────────────────────────────────────────────────────┘

import asyncio
import os
import sys
import threading
import shutil
import warnings
import dotenv

warnings.filterwarnings("ignore", message=".*The `fitz` API is deprecated.*")

# Load configuration: accept BOTH .env.example-derived file names for
# backwards compatibility with either source project (rule C8).
for env_file in [".env", "../.env", "config.env", "../config.env"]:
    if os.path.exists(env_file):
        dotenv.load_dotenv(env_file, override=False)

from tracer import logger
from pulse.webkeeper import WebKeeper

try:
    WebKeeper().start_async()
    logger.info("✅ Unified keep-alive server started (routes: /, /health, /ping)")
except Exception as e:
    logger.error(f"❌ Failed to start keep-alive server: {e}")

from scriptorium import works
from core.corestate import *
from sentinel.dialogstream import setup_conversation_handler
from sentinel.cmdvault import set_bot_commands
from core.nexus import bot, settings, images
from core.betapass import BETA
from pyrogram import Client as RoxyBot, errors
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.handlers.handler import Handler
import pyrogram.client

# ── Kurigram plugin-loader compatibility patch (kept from PDF BOT) ──
_orig_plugin_handlers = getattr(pyrogram.client, "_plugin_handlers", None)
if _orig_plugin_handlers:
    def _safe_plugin_handlers(target):
        try:
            handlers = _orig_plugin_handlers(target)
            if not handlers:
                return None
            valid = [item for item in handlers if isinstance(item, (list, tuple)) and len(item) == 2
                     and isinstance(item[0], Handler) and isinstance(item[1], int)]
            return valid if valid else None
        except Exception:
            return None
    pyrogram.client._plugin_handlers = _safe_plugin_handlers

# ── Kurigram Message.reply quote-parameter compatibility patch ──
import functools
from pyrogram.types import Message

for _method_name in [
    "reply", "reply_text", "reply_photo", "reply_document", "reply_audio",
    "reply_video", "reply_animation", "reply_sticker", "reply_voice",
    "reply_media_group", "reply_location", "reply_contact",
]:
    _orig_m = getattr(Message, _method_name, None)
    if _orig_m and callable(_orig_m):
        def _make_msg_wrapper(fn, name):
            @functools.wraps(fn)
            async def _msg_wrapper(self, *args, **kwargs):
                quote = kwargs.pop("quote", None)
                if quote is False:
                    send_name = name.replace("reply_", "send_").replace("reply", "send_message")
                    send_fn = getattr(self._client, send_name, None)
                    if send_fn:
                        kwargs.pop("reply_parameters", None)
                        return await send_fn(self.chat.id, *args, **kwargs)
                return await fn(self, *args, **kwargs)
            return _msg_wrapper
        setattr(Message, _method_name, _make_msg_wrapper(_orig_m, _method_name))

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

if not bot.API_TOKEN or not bot.API_HASH or not bot.API_ID:
    logger.error("API_ID, API_HASH and BOT_TOKEN (or API_TOKEN) are mandatory credentials.")
    sys.exit("Error: Missing mandatory bot credentials.")


class PdfZipToolkitBotApp(RoxyBot):
    def __init__(self) -> None:
        super().__init__(
            name="PdfZipToolkitBot",
            api_id=bot.API_ID,
            api_hash=bot.API_HASH,
            bot_token=bot.API_TOKEN,
            # The PDF-ops router (pdftools/reactor/* incl. ops/* and textcraft/*)
            # is auto-loaded by Kurigram's smart plugin scanner, exactly like the
            # original PDF BOT scanned "dispatch". Every OTHER handler package
            # (archive/, downloader/, admin/, user/, sentinel/gatepass+pipeline,
            # bridge/) is imported explicitly below in start(), the same pattern
            # both source bots already used for their own extra plugin folders.
            plugins={"root": "pdftools"},
            workers=20,
            max_concurrent_transmissions=20,
        )

    async def start(self, *args, **kwargs):
        if dataBASE.MONGODB_URI:
            b_users, b_chats = await db.get_banned()
            BANNED_USR_DB.extend(b_users)
            BANNED_GRP_DB.extend(b_chats)

            beta_users = await db.get_beta()
            BETA.extend(beta_users)

            users = await db.get_all_users()
            async for user in users:
                if user.get("thumb", False):
                    CUSTOM_THUMBNAIL_U.append(user["id"])

            groups = await db.get_all_chats()
            async for group in groups:
                GROUPS.append(group["id"])
                if group.get("thumb", False):
                    CUSTOM_THUMBNAIL_C.append(group["id"])

            users = await db.get_all_users()
            async for user in users:
                user_id = user.get("id")
                if user.get("api") or user.get("fname") or user.get("capt"):
                    DATA[user_id] = [0, 0, 0]
                    DATA[user_id][0] = 1 if user.get("api") else 0
                    DATA[user_id][1] = 1 if user.get("fname") else 0
                    DATA[user_id][2] = 1 if user.get("capt") else 0

        try:
            await super().start(*args, **kwargs)
        except errors.FloodWait as e:
            logger.warning(f"FloodWait {e.value} seconds... waiting...")
            await asyncio.sleep(e.value)
            await super().start(*args, **kwargs)

        try:
            msg = await self.get_messages("roxybasicneedbot1", 169)
            if msg and msg.photo:
                images.WELCOME_PIC = msg.photo.file_id
                logger.info(f"✅ Dynamic welcome photo loaded: {images.WELCOME_PIC}")
        except Exception as e:
            logger.warning(f"⚠️ Failed to fetch dynamic welcome photo: {e}")

        logger.info("🔧 Setting up conversation message handler...")
        setup_conversation_handler(self)
        logger.info("✅ Conversation handler setup complete")

        # ── Update visibility (diagnostics) ─────────────────────────────
        # One log line for EVERY incoming update, at group -1001 so it runs
        # before sentinel/pipeline's global gate at -1000 (same group would
        # be mutually exclusive with it) and before the conversation handler
        # at -100. It never stops propagation.
        from pyrogram.handlers import RawUpdateHandler

        async def _log_incoming_update(client, update, users, chats):
            try:
                parts = [type(update).__name__]
                msg = (
                    getattr(update, "message", None)
                    or getattr(update, "edited_message", None)
                    or getattr(update, "editable_message", None)
                )
                if msg is not None:
                    peer = getattr(msg, "peer_id", None)
                    peer_id = (
                        getattr(peer, "channel_id", None)
                        or getattr(peer, "chat_id", None)
                        or getattr(peer, "user_id", None)
                    )
                    text = (
                        getattr(msg, "text", None)
                        or getattr(msg, "caption", None)
                        or ""
                    ).replace("\n", " ")[:120]
                    sender = getattr(getattr(msg, "from_id", None), "user_id", None)
                    parts.append(f"chat={peer_id} from={sender} text={text!r}")
                cb = getattr(update, "callback_query", None)
                if cb is not None:
                    parts.append(
                        "cb_user={} data={!r}".format(
                            getattr(getattr(cb, "from_user", None), "id", None),
                            getattr(cb, "data", None),
                        )
                    )
                logger.info("📥 " + " | ".join(parts))
            except Exception:
                logger.debug("update-logger failed", exc_info=True)

        self.add_handler(RawUpdateHandler(_log_incoming_update), group=-1001)
        logger.info("✅ Update logger armed (group -1001)")

        # Explicitly import every handler package that is NOT under the
        # "pdftools" plugin-scan root (rule G: one entry point, no feature
        # silently skipped because it lives outside the auto-scanned folder).
        import sentinel.gatepass          # ban / force-sub filters + roxybot_check_sub callback
        import sentinel.pipeline          # the ONE global ban->fsub->stop-bot gate
        import archive.receiver           # smart file receiver (rule C14)
        import archive.create_flow        # /create flow (rule C12)
        import archive.queue              # /files
        import archive.folders            # /folder
        import archive.sharelinks         # /share /mylinks
        import archive.unzip              # /unzip advanced archive extractor (Phase 2, section N)
        import downloader.fetcher         # ONE unified URL / cloud-link downloader (rule C13)
        import downloader.webnab          # Telegram-link / Google-Drive-to-PDF ingest (called by fetcher, rule C13)
        import downloader.inline.searcher
        import downloader.inline.pdfpicker
        import downloader.inline.pdfelector
        import downloader.inline.openinbot
        import downloader.inline.fallback
        import admin.dashboard            # /dashboard /admin /panel /report /stop /set
        import admin.broadcast            # /cast /send
        import admin.ban                  # /ban /unban
        import user.start                 # /start (+ dl_ deep-link)
        import user.help_stats            # /help /stats /cancel
        import user.settings              # settings panel + /addthumb /delthumb /viewthumb + /unzippwds
        import user.lang                  # /lang
        import user.donate                # /donate
        import user.rename                # /rename
        import user.groupdoc              # /analyse /check (groups)
        import user.groupwelcome          # group welcome
        import bridge                     # B2B bridge (aiogram nexus + webhook relay)

        # Class-level @RoxyBot.on_* decorators only stash handlers on
        # func.handlers; Pyrogram consumes that stash ONLY for plugin-root
        # modules ("pdftools"). Wire up everything imported above - without
        # this the bot booted cleanly but had NO /start, /lang, settings,
        # /unzip, admin or gate handlers at all (23 vs ~116 registered).
        from sentinel.handlerreg import register_deferred_handlers
        _deferred = register_deferred_handlers(self)
        logger.info(
            f"✅ Registered {_deferred} deferred handlers from explicitly imported modules"
        )

        myID.append(await self.get_me())
        await set_bot_commands(self)

        _force_channels = []
        if settings.UPDATE_CHANNEL:
            _force_channels.append(int(settings.UPDATE_CHANNEL))
        if settings.UPDATE_CHANNEL_2:
            _force_channels.append(int(settings.UPDATE_CHANNEL_2))
        for extra_ch in settings.FORCE_SUB_CHANNELS:
            if extra_ch and int(extra_ch) not in _force_channels:
                _force_channels.append(int(extra_ch))
        settings.FORCE_SUB_CHANNELS = _force_channels[:3]

        for _ch_id in settings.FORCE_SUB_CHANNELS:
            try:
                _ch_info = await self.get_chat(_ch_id)
                if not _ch_info or not _ch_info.username:
                    _inv = await self.create_chat_invite_link(_ch_id)
                    _inv_link = _inv.invite_link
                else:
                    _inv_link = f"https://telegram.dog/{_ch_info.username}"
                invite_link.append({"channel_id": _ch_id, "invite_link": _inv_link})
            except errors.ChannelInvalid:
                logger.warning(f"Bot is not admin in channel {_ch_id}")
                settings.FORCE_SUB_CHANNELS = [c for c in settings.FORCE_SUB_CHANNELS if c != _ch_id]
            except Exception as error:
                logger.error(f"⚠️ FORCE SUBSCRIPTION ERROR for {_ch_id}: {error}", exc_info=True)

        logger.info(
            f"\n❤ BOT ID: {myID[0].id}\n❤ BOT NAME: {myID[0].first_name}\n"
            f"❤ BOT USERNAME: {myID[0].username}\n\n❤ PDF & Zip Maker Toolkit Bot\n"
        )

        if settings.SEND_RESTART:
            if len(works["u"]):
                for u in works["u"]:
                    try:
                        from sentinel import getLang, translate
                        lang_code = await getLang(int(u))
                        msg, btn = await translate(text="RESTART", button="RESTART['btn']", lang_code=lang_code)
                        await self.send_message(chat_id=int(u), text=msg, reply_markup=btn)
                    except Exception:
                        pass
            if len(works["g"]):
                for g in works["g"]:
                    try:
                        await self.send_message(chat_id=int(g[0]), text=f"restarted.. {g[1]}")
                    except Exception:
                        pass

        from core.ledger import log
        if log.LOG_CHANNEL:
            try:
                if len(invite_link) > 0:
                    _ch_info_str = "\n".join(f"  • {ch['invite_link']}" for ch in invite_link)
                    caption = f"{myID[0].first_name} started successfully...✅\n\nFORCED CHANNELS ({len(invite_link)}):\n{_ch_info_str}\n"
                else:
                    caption = f"{myID[0].first_name} started successfully...✅"

                if log.LOG_FILE and log.LOG_FILE[-4:] == ".log":
                    doc = f"./{log.LOG_FILE}"
                    markUp = InlineKeyboardMarkup([
                        [InlineKeyboardButton("♻️ refresh log ♻️", callback_data="log")],
                        [InlineKeyboardButton("◎ Close ◎", callback_data="close|admin")],
                    ])
                else:
                    doc = images.THUMBNAIL_URL
                    markUp = InlineKeyboardMarkup([[InlineKeyboardButton("◎ close ◎", callback_data="close|admin")]])

                await self.send_document(chat_id=int(log.LOG_CHANNEL), document=doc, caption=caption, reply_markup=markUp)
            except errors.ChannelInvalid:
                log.LOG_CHANNEL = False
                logger.warning("Bot is not admin in LOG_CHANNEL")
            except Exception as error:
                logger.error(f"⚠️ ERROR IN LOG CHANNEL - {error}", exc_info=True)

        logger.info(f"Registered handler groups: {list(self.dispatcher.groups.keys())}")
        for g, h in self.dispatcher.groups.items():
            logger.info(f"Group {g}: {len(h)} handlers registered")

    async def stop(self, *args):
        await super().stop()


if __name__ == "__main__":
    work_path = f"{os.path.abspath(os.getcwd())}/work/roxybasicneedbot"
    if os.path.exists(work_path):
        for chat in os.listdir(work_path):
            if f"{chat}".startswith("-100"):
                works["g"].append([chat, [user for user in os.listdir(f"{work_path}/{chat}")]])
            else:
                works["u"].append(chat)
        shutil.rmtree(f"{os.path.abspath(os.getcwd())}/work")

    os.makedirs("work/roxybasicneedbot", exist_ok=True)

    app = PdfZipToolkitBotApp()
    app.run()

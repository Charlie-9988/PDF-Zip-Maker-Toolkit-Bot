# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   ONE global security pipeline (rules C3, C5, quality         │
# │   checklist: "ban -> force-sub -> stop-bot -> commands")       │
# ├─────────────────────────────────────────────────────────────┤
# │  NEW module (not a straight port): both source bots enforced  │
# │  ban/force-sub differently (ZIP BOT: a single group=-1000     │
# │  interceptor with StopPropagation; PDF BOT: per-handler        │
# │  filters). This module unifies both into ONE top-priority      │
# │  interceptor so there is exactly one place that decides        │
# │  whether a message is allowed through, in the required order. │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from pyrogram import Client as RoxyBot, filters, StopPropagation
from pyrogram.types import Message
from core.nexus import settings, dm
from core.corestate import dataBASE
from sentinel.gatepass import stopBot, bannedUsers, bannedGroups, notSubscribed, send_force_sub_message
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

_ban_notified = set()
_fsub_notified = set()


@RoxyBot.on_message(filters.incoming, group=-1000)
async def global_security_gate(client: RoxyBot, message: Message):
    """Runs before every other handler: stop-bot -> ban -> force-sub (rules C3/C5)."""
    if not message.from_user:
        return

    user_id = message.from_user.id
    is_admin = user_id in dm.ADMINS

    # 1) stop-bot switch (admins always pass, /stop itself always passes - see stopBot())
    if not is_admin and await stopBot(None, client, message):
        raise StopPropagation

    # 2) global ban check (rule C3) - always let /start through so the ban message can show.
    if not is_admin and await bannedUsers(None, client, message):
        if message.text and message.text.strip().startswith("/start"):
            return
        if user_id not in _ban_notified:
            _ban_notified.add(user_id)
            reason = "No reason provided"
            if dataBASE.MONGODB_URI:
                info = await db.get_ban_info(user_id)
                reason = info.get("reason") or reason
            try:
                await message.reply_text(
                    f"🚫 <b>You are banned!</b>\n\n<blockquote>Reason: {reason}</blockquote>"
                )
            except Exception as e:
                logger.debug(f"Could not send ban notice: {e}")
        raise StopPropagation

    # 3) force-subscribe check (rule C5) - always let /start through, it handles its own check.
    if message.text and message.text.strip().startswith("/start"):
        return
    if await notSubscribed(None, client, message):
        if user_id not in _fsub_notified:
            _fsub_notified.add(user_id)
            await send_force_sub_message(message)
        raise StopPropagation

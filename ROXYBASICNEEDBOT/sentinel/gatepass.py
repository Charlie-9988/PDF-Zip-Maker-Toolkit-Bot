# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │     Unified security gate: ban / force-sub / stop-bot         │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT sentinel/gatepass.py (UPDATE_CHANNEL*,     │
# │            2 channels) + ZIP BOT plugins/roxybot_forcesub.py  │
# │            (FORCE_SUB_CHANNELS, up to 3, "roxybot_check_sub") │
# │  Rule refs: C3 (ban), C5 (force-sub, up to 3 channels, one    │
# │             callback family kept: "roxybot_check_sub")        │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

import re
from core.nexus import settings, dm, group
from core.corestate import dataBASE, BANNED_USR_DB, BANNED_GRP_DB, GROUPS, invite_link
from core.i18n import LANG_MAP as langList
from pyrogram import Client as RoxyBot, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant

if dataBASE.MONGODB_URI:
    from ledger.safebox import db


async def stopBot(_, __, message: Message) -> bool:
    if (message.chat.id in dm.ADMINS) and message.text == "/stop":
        return False
    return True if settings.STOP_BOT else False


async def _stop_bot_filter(flt, client, message):
    return await stopBot(flt, client, message)


stop_bot = filters.create(_stop_bot_filter)


async def bannedUsers(_, __, message: Message) -> bool:
    """
    Global ban filter (rule C3). Honours BOTH schema fields that may exist
    on a user document after the merge: "banned" (PDF BOT / unified) and the
    legacy ZIP BOT field "is_banned" (read via ledger.safebox which already
    normalises both into BANNED_USR_DB at startup).
    """
    if not message.from_user:
        return False
    if (
        (message.from_user.id in dm.BANNED_USERS)
        or ((dm.ADMIN_ONLY) and (message.from_user.id not in dm.ADMINS))
        or ((dataBASE.MONGODB_URI) and (message.from_user.id in BANNED_USR_DB))
    ):
        return True
    return False


async def _banned_user_filter(flt, client, message):
    return await bannedUsers(flt, client, message)


banned_user = filters.create(_banned_user_filter)


async def bannedGroups(_, __, message: Message) -> bool:
    if (
        (message.chat.id in group.BANNED_GROUP)
        or ((group.ADMIN_GROUP_ONLY) and (message.chat.id not in group.ADMIN_GROUPS))
        or ((dataBASE.MONGODB_URI) and (message.chat.id in BANNED_GRP_DB))
    ):
        return True
    return False


async def _banned_group_filter(flt, client, message):
    return await bannedGroups(flt, client, message)


banned_group = filters.create(_banned_group_filter)


async def setDb(_, bot_client: RoxyBot, message: Message):
    if (dataBASE.MONGODB_URI) and (message.chat.id not in GROUPS):
        from core.ledger import log
        await log.newUser(bot_client, message, False, False)
        GROUPS.append(message.chat.id)
    return True


async def _set_db_filter(flt, client, message):
    return await setDb(flt, client, message)


set_db = filters.create(_set_db_filter)


async def extract_data(data: str):
    """Extract lang_code, refer_id, get_pdf, md5_str from a /start deep-link payload."""
    lang_code = re.search(r"\-l(\w+)\-", data)
    refer_id = re.search(r"\-r(\w+)\-", data)
    get_pdf = re.search(r"\-g(\w+)\-", data)
    md5_str = re.search(r"\-m(\w+)\-", data)
    return (
        lang_code.group(1) if lang_code else None,
        refer_id.group(1) if refer_id else None,
        get_pdf.group(1) if get_pdf else None,
        md5_str.group(1) if md5_str else None,
    )


async def notSubscribed(_, bot_client: RoxyBot, message: Message):
    """
    Force-sub filter (rule C5). ``invite_link`` is populated at startup from
    ``settings.FORCE_SUB_CHANNELS`` (up to 3 channels, unifying ZIP BOT's
    FORCE_SUB_CHANNELS env list and PDF BOT's UPDATE_CHANNEL / UPDATE_CHANNEL_2).
    """
    if not message.from_user:
        return False

    if message.text and message.text.startswith("/start"):
        if "-" in message.text:
            lang_code, referID, get_pdf, md5_str = await extract_data(f"{message.text}-")
            if lang_code and settings.MULTI_LANG_SUP and lang_code in langList:
                from sentinel import util
                util.userLang[message.chat.id] = lang_code
        else:
            referID = None

        from sentinel import util
        lang_code = await util.getLang(message.chat.id)
        if dataBASE.MONGODB_URI:
            from core.ledger import log
            await log.newUser(bot_client, message, lang_code, referID)

    if len(invite_link) == 0:
        return False

    for ch_info in invite_link:
        try:
            userStatus = await bot_client.get_chat_member(int(ch_info["channel_id"]), message.from_user.id)
            if userStatus.status == enums.ChatMemberStatus.BANNED:
                return True
        except UserNotParticipant:
            return True
        except Exception as error:
            import logging
            logging.getLogger("RoxyBot").error(
                f"Error checking forcesub member in channel {ch_info['channel_id']} for user {message.from_user.id}: {error}"
            )
            pass
    return False


async def _not_subscribed_filter(flt, client, message):
    return await notSubscribed(flt, client, message)


not_subscribed = filters.create(_not_subscribed_filter)


# ------------------------------------------------------------------
# Ported from ZIP BOT's roxybot_forcesub.py (rule C5): keep the exact
# "roxybot_check_sub" callback name/prefix as the ONE re-check button for
# force-subscribe across the whole merged bot (no second recheck handler
# is registered anywhere else).
# ------------------------------------------------------------------
def force_sub_buttons() -> InlineKeyboardMarkup:
    buttons = []
    for ch_info in invite_link:
        url = ch_info.get("invite_link") or f"https://t.me/c/{str(ch_info['channel_id']).replace('-100', '')}"
        buttons.append([InlineKeyboardButton("📢 Join Channel", url=url)])
    buttons.append([InlineKeyboardButton("✅ I've Joined - Refresh", callback_data="roxybot_check_sub")])
    return InlineKeyboardMarkup(buttons)


async def send_force_sub_message(message: Message):
    text = (
        "🔒 <b>Access Restricted!</b>\n\n"
        "<blockquote>To use this bot, please join our required channel(s) first, "
        "then tap <b>I've Joined - Refresh</b>.</blockquote>\n\n"
        "<blockquote>⚡ PDF & Zip Maker Toolkit Bot</blockquote>"
    )
    try:
        await message.reply_text(text=text, reply_markup=force_sub_buttons(), disable_web_page_preview=True)
    except Exception:
        pass


@RoxyBot.on_callback_query(filters.regex("^roxybot_check_sub$"))
async def roxybot_check_sub_callback(client: RoxyBot, callback_query: CallbackQuery):
    """Re-check force-subscribe status (ONE recheck handler, rule C5)."""
    user_id = callback_query.from_user.id
    still_missing = []
    for ch_info in invite_link:
        try:
            member = await client.get_chat_member(int(ch_info["channel_id"]), user_id)
            if member.status == enums.ChatMemberStatus.BANNED:
                still_missing.append(ch_info)
        except UserNotParticipant:
            still_missing.append(ch_info)
        except Exception:
            pass

    if not still_missing:
        await callback_query.answer("✅ Subscription verified! Send /start to begin.", show_alert=True)
        try:
            await callback_query.message.edit_text(
                "✅ <b>Subscription Verified!</b>\n\nYou can now use the bot. Send /start to begin.\n\n"
                "⚡ <b>PDF & Zip Maker Toolkit Bot</b>"
            )
        except Exception:
            pass
    else:
        await callback_query.answer("❌ You haven't joined all required channels yet!", show_alert=True)

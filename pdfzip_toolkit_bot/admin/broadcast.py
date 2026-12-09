# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /cast /send - unified broadcast (rule C2)                   │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT dispatch/operator.py's /send (richer:       │
# │  copy/forward to broadcast/pm/non-subscribers, with an inline  │
# │  menu) + ZIP BOT plugins/roxybot_broadcast.py's /cast (simple, │
# │  reply-and-go). PDF BOT's /send is kept as the ONE broadcast   │
# │  engine; ZIP BOT's /cast is now an alias that jumps straight   │
# │  to the "copy to all subscribers" path (no menu), matching its │
# │  original simple UX.                                           │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import asyncio
import datetime
import time
import os
from pyrogram import Client as RoxyBot, filters, enums
from pyrogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.errors import InputUserDeactivated, UserNotParticipant, FloodWait, UserIsBlocked, PeerIdInvalid
from core.nexus import settings, dm
from core.corestate import dataBASE
from sentinel import ask
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

BROADCAST = False


async def broadcast_messages(bot_client, user_id: int, message, info, force=False):
    try:
        if force:
            from core.corestate import invite_link
            for ch_info in invite_link:
                try:
                    user_status = await bot_client.get_chat_member(str(ch_info["channel_id"]), user_id)
                    if user_status.status == enums.ChatMemberStatus.BANNED:
                        return False, "Subscribed"
                except FloodWait as e:
                    await asyncio.sleep(e.value)
                except UserNotParticipant:
                    pass
                except Exception:
                    pass
        if info == "copy":
            await message.copy(chat_id=user_id)
        else:
            await message.forward(chat_id=user_id)
        return True, "Success"
    except FloodWait as e:
        await asyncio.sleep(e.value)
        return await broadcast_messages(bot_client, user_id, message, info, force)
    except InputUserDeactivated:
        await db.delete_user(int(user_id))
        return False, "Deleted"
    except UserIsBlocked:
        return False, "Blocked"
    except PeerIdInvalid:
        await db.delete_user(int(user_id))
        return False, "Error"
    except Exception as e:
        logger.error(f"Error broadcasting message to {user_id}: {e}")
        return False, "Error"


async def _run_broadcast(bot_client: RoxyBot, status_msg: Message, broadcast_msg: Message, mode: str, force: bool):
    """mode: 'copy' | 'forward'. Shared by /send's menu AND /cast's direct path."""
    global BROADCAST
    if BROADCAST:
        await status_msg.edit_text("⚠️ Already broadcasting something else. Please wait.")
        return
    BROADCAST = True
    try:
        users = await db.get_all_users()
        total_users = await db.total_users_count()
        start_time = time.time()
        done = blocked = deleted = failed = success = subscribed = 0

        async for user in users:
            ok, feed = await broadcast_messages(bot_client, int(user["id"]), broadcast_msg, mode, force=force)
            if ok:
                success += 1
            elif feed == "Blocked":
                blocked += 1
            elif feed == "Deleted":
                deleted += 1
            elif feed == "Subscribed":
                subscribed += 1
            else:
                failed += 1
            done += 1
            await asyncio.sleep(0.05)
            if done % 50 == 0:
                try:
                    await status_msg.edit_text(
                        f"📢 <b>Broadcasting...</b>\n\n✅ Success: {success}\n❌ Failed: {failed}\n"
                        f"🚫 Blocked: {blocked}\n💀 Deleted: {deleted}\n📊 Progress: {done}/{total_users}"
                    )
                except Exception:
                    pass

        time_taken = datetime.timedelta(seconds=int(time.time() - start_time))
        extra = f"\n\n🎉 Subscribed: {subscribed}" if force else ""
        await status_msg.edit_text(
            f"<b>✅ Broadcast Complete!</b>\n\n"
            f"<blockquote>Completed in {time_taken}\n\nTotal: {total_users}\nSuccess: {success}\n"
            f"Failed: {failed}\nBlocked: {blocked}\nDeleted: {deleted}{extra}</blockquote>"
        )
    finally:
        BROADCAST = False


@RoxyBot.on_message(filters.command("send") & filters.user(dm.ADMINS) & filters.private, group=0)
async def send_broadcast_cmd(bot_client: RoxyBot, message: Message):
    """/send - full menu: broadcast / pm / non-subscribers, copy or forward (PDF BOT, kept as the base)."""
    if not message.reply_to_message:
        error = await message.reply("⚙ Processing...", quote=True)
        await asyncio.sleep(1)
        return await error.edit("Please reply to a message with /send.")

    msg = await message.reply_to_message.reply("⚙ Processing...", quote=True)
    await message.delete()
    return await msg.edit(
        text="⚙ SEND MESSAGE:\n\nNow, select an option below.",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 ↓ BROADCAST ↓ 📢", callback_data="roxybasicneedbot")],
            [InlineKeyboardButton("🔸 COPY 🔸", callback_data="send|copy|broad"),
             InlineKeyboardButton("🔸 FORWARD 🔸", callback_data="send|forw|broad")],
            [InlineKeyboardButton("👤 ↓ PM ↓ 👤", callback_data="roxybasicneedbot")],
            [InlineKeyboardButton("🔸 COPY 🔸", callback_data="send|copy|pm"),
             InlineKeyboardButton("🔸 FORWARD 🔸", callback_data="send|forw|pm")],
            [InlineKeyboardButton("📢 NON SUBSCRIBERS 📢", callback_data="roxybasicneedbot")],
            [InlineKeyboardButton("🔸 COPY 🔸", callback_data="send|copy|not"),
             InlineKeyboardButton("🔸 FORWARD 🔸", callback_data="send|forw|not")],
        ]),
    )


@RoxyBot.on_message(filters.command("cast") & filters.user(dm.ADMINS) & filters.private, group=0)
async def cast_broadcast_cmd(bot_client: RoxyBot, message: Message):
    """/cast - ZIP BOT's simple alias: reply to a message, copy it to every user, no menu."""
    if not message.reply_to_message:
        await message.reply_text(
            "📢 <b>Broadcast Command</b>\n\n<b>Usage:</b> reply to a message with /cast\n\n"
            "The replied message will be copied to all bot users.\n\n(Same engine as /send|copy|broad.)"
        )
        return
    if not dataBASE.MONGODB_URI:
        await message.reply_text("❌ Database not configured - cannot broadcast.")
        return
    broadcast_msg = message.reply_to_message
    total_users = await db.total_users_count()
    status_msg = await message.reply_text(f"📢 <b>Starting broadcast...</b>\n\n👥 Total users: {total_users}")
    await _run_broadcast(bot_client, status_msg, broadcast_msg, mode="copy", force=False)


@RoxyBot.on_callback_query(filters.regex("^send"))
async def execute_broadcast(bot_client: RoxyBot, callback_query: CallbackQuery):
    try:
        data = callback_query.data
        _, mode, target = data.split("|")
        if target == "broad" and not dataBASE.MONGODB_URI:
            return await callback_query.answer("Database not configured.")

        if target in ("broad", "not"):
            if target == "not" and not settings.FORCE_SUB_CHANNELS:
                return await callback_query.answer("First configure a force-subscribe channel.")
            await callback_query.answer("⚙ Processing...")
            broadcast_msg = callback_query.message.reply_to_message
            total_users = await db.total_users_count()
            await callback_query.message.edit(
                text=f"⚙ Started Broadcasting...\nTotal {total_users} users\n\n↓ MESSAGE ↓"
            )
            await _run_broadcast(bot_client, callback_query.message, broadcast_msg, mode=mode, force=(target == "not"))

        elif target == "pm":
            await callback_query.answer("⚙ Processing...")
            user_id_msg = await ask(bot_client, chat_id=callback_query.from_user.id,
                                     text="Now send me the target ID/Username.\n\n/cancel to exit")
            if not user_id_msg or not user_id_msg.text or user_id_msg.text == "/cancel":
                return
            chat = user_id_msg.text
            try:
                chat = int(user_id_msg.text)
            except Exception:
                pass
            try:
                try:
                    user_info = await bot_client.get_users(chat)
                except Exception:
                    user_info = await bot_client.get_chat(chat)
            except Exception as e:
                return await user_id_msg.reply(f"Can't process this message. Reason: {e}", quote=True)

            forward_msg = callback_query.message.reply_to_message
            try:
                if mode == "copy":
                    await forward_msg.copy(user_info.id)
                else:
                    await forward_msg.forward(user_info.id)
            except Exception as error:
                return await user_id_msg.reply(f"Can't forward message. Reason: {error}")
            return await user_id_msg.reply("Successfully forwarded.")
    except Exception as e:
        logger.error(f"Error executing broadcast: {e}", exc_info=True)

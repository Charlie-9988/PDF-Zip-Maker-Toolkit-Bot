# ┌─────────────────────────────────────────────────────────────┐
# │                    𝗗𝗗𝗗𝗗•𝗙𝗮𝗸𝗰𝗴ℕ𝗮𝗣𝗶𝗲𝗴                     │
# │            The Ultimate Telegram PDF & Zip Toolkit             │
# ├─────────────────────────────────────────────────────────────┤
# │  Created by: RoxyBasicNeedBot                               │
# │  GitHub    : https://github.com/RoxyBasicNeedBot            │
# │  Telegram  : https://t.me/roxybasicneedbot1                 │
# │  Website   : https://roxybasicneedbot.unaux.com             │
# │  YouTube   : @roxybasicneedbot                              │
# ├─────────────────────────────────────────────────────────────┤
# │      Bot Developer, Automation Architect & Python Coder      │
# │        © 2026 RoxyBasicNeedBot. All Rights Reserved.        │
# └─────────────────────────────────────────────────────────────┘

import asyncio
from pyrogram import Client as RoxyBot, filters, enums
from pyrogram.types import Message, CallbackQuery, InputMediaPhoto, InlineKeyboardButton, InlineKeyboardMarkup
from pyrogram.enums import ChatType, ChatMemberStatus
from core.nexus import settings, dm, images
from core.corestate import CUSTOM_THUMBNAIL_U, CUSTOM_THUMBNAIL_C, DATA, dataBASE, myID
from sentinel import util, getLang, translate, createBUTTON, ask
from core.i18n import disLang
from tracer import logger

if dataBASE.MONGODB_URI:
    from ledger.safebox import db

@RoxyBot.on_callback_query(filters.regex("^set"))
async def _settings(bot_client: RoxyBot, callbackQuery: CallbackQuery):
    try:
        lang_code = await getLang(callbackQuery.message.chat.id)
        parts = callbackQuery.data.split("|", 1)
        if len(parts) < 2:
            return await callbackQuery.answer()
        data = parts[1]

        if not (data.startswith("set|lang")) and (
            callbackQuery.message.chat.type != ChatType.PRIVATE
            and callbackQuery.from_user.id not in dm.ADMINS
        ):
            userStat = await bot_client.get_chat_member(
                callbackQuery.message.chat.id, callbackQuery.from_user.id
            )
            if userStat.status not in [
                ChatMemberStatus.ADMINISTRATOR,
                ChatMemberStatus.OWNER,
            ]:
                return await callbackQuery.answer("😑")

        if data == "B":  # Home|B will redirect to settings
            if not dataBASE.MONGODB_URI:
                defalt, _ = await translate(
                    text="SETTINGS['default'][0]", lang_code=lang_code
                )
                args = [
                    f"{callbackQuery.from_user.mention}",
                    f"{callbackQuery.from_user.id}",
                    f"@{callbackQuery.from_user.username}"
                    if callbackQuery.from_user.username
                    else "❌",
                    "❌",
                    disLang(lang_code),
                    defalt,
                    defalt,
                    defalt,
                    defalt,
                ]
                await callbackQuery.edit_message_media(
                    InputMediaPhoto(images.THUMBNAIL_URL)
                )

            else:
                user_data = await db.get_user_data(callbackQuery.message.chat.id)
                if not user_data:
                    error, errorCB = await translate(
                        text="SETTINGS['error']",
                        button="SETTINGS['back'][0]",
                        lang_code=lang_code,
                    )
                    return await callbackQuery.edit_message_caption(
                        caption=error, reply_markup=errorCB
                    )

                defalt, _ = await translate(
                    text="SETTINGS['default']", lang_code=lang_code
                )
                args = [
                    f"{callbackQuery.from_user.mention}",
                    f"{callbackQuery.from_user.id}",
                    f"@{callbackQuery.from_user.username}"
                    if callbackQuery.from_user.username
                    else "❌",
                    user_data.get("join_date", "N/A"),
                    disLang(lang_code),
                    f"`{user_data['api']}`" if user_data.get("api", 0) else defalt[0],
                    defalt[1] if user_data.get("thumb", 0) else defalt[0],
                    f"`{user_data['capt']}`" if user_data.get("capt", 0) else defalt[0],
                    f"`{user_data['fname']}`" if user_data.get("fname", 0) else defalt[0],
                ]
                await callbackQuery.edit_message_media(
                    InputMediaPhoto(user_data["thumb"])
                    if user_data.get("thumb", 0)
                    else InputMediaPhoto(images.THUMBNAIL_URL)
                )

            tTXT, tBTN = await translate(
                text="HOME['HomeB']", button="HOME['HomeBCB']", lang_code=lang_code
            )
            return await callbackQuery.edit_message_caption(
                caption=tTXT.format(*args), reply_markup=tBTN
            )

        if data == "B2S":
            _, tBTN = await translate(
                button="HOME['HomeBCB']", lang_code=lang_code
            )
            return await callbackQuery.message.edit_reply_markup(tBTN)

        if not data.startswith("lang") and not dataBASE.MONGODB_URI:
            tTXT, tBTN = await translate(
                text="STATUS_MSG['NO_DB']", lang_code=lang_code
            )
            return await callbackQuery.answer(tTXT)

        user_id = callbackQuery.from_user.id
        chat_id = callbackQuery.message.chat.id
        chat_type = callbackQuery.message.chat.type

        if data.startswith("lang"):
            if data == "lang":
                tTXT, change = await translate(
                    text="SETTINGS['lang']",
                    button="SETTINGS['chgLang']",
                    lang_code=lang_code,
                )
                from core.i18n import LANG_MAP
                from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

                keyboard = [
                    [InlineKeyboardButton(f"{LANG_MAP[key]['flag']} {LANG_MAP[key]['name']}", callback_data=f"set|lang|{key}")]
                    for key in LANG_MAP
                ]
                
                # change is an InlineKeyboardMarkup with a back button. We append its first row.
                if change and hasattr(change, 'inline_keyboard') and change.inline_keyboard:
                    keyboard.append(change.inline_keyboard[0])
                
                return await callbackQuery.message.edit(text=tTXT, reply_markup=InlineKeyboardMarkup(keyboard))
            else:
                lang = data.split("|", 1)[1]
                
                if dataBASE.MONGODB_URI:
                    if chat_type == ChatType.PRIVATE and lang != settings.DEFAULT_LANG:
                        await db.set_key(
                            id=callbackQuery.message.chat.id, key="lang", value=lang
                        )
                    elif chat_type != ChatType.PRIVATE and lang != settings.DEFAULT_LANG:
                        await db.set_key(
                            id=callbackQuery.message.chat.id,
                            key="lang",
                            value=lang,
                            typ="group",
                        )
                    elif chat_type == ChatType.PRIVATE and lang == settings.DEFAULT_LANG:
                        await db.dlt_key(id=callbackQuery.message.chat.id, key="lang")
                    elif chat_type != ChatType.PRIVATE and lang == settings.DEFAULT_LANG:
                        await db.dlt_key(
                            id=callbackQuery.message.chat.id, key="lang", typ="group"
                        )
            _, __ = await translate(
                text="SETTINGS['feedback']",
                button="SETTINGS['feedbtn']",
                lang_code=lang,
            )
            await callbackQuery.message.reply_text(
                text=_.format(disLang(lang)), reply_markup=__
            )

        elif data.startswith("thumb"):
            if data == "thumb":
                if user_id in CUSTOM_THUMBNAIL_U:
                    _, tBTN = await translate(
                        button="SETTINGS['thumb'][1]", order=121, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
                else:
                    _, tBTN = await translate(
                        button="SETTINGS['thumb'][0]", order=111, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
            elif data == "thumb+":
                tTXT, tBTN = await translate(
                    text="SETTINGS['ask']",
                    button="SETTINGS['wait']",
                    order=111,
                    lang_code=lang_code,
                )
                await callbackQuery.edit_message_caption(
                    caption=tTXT[0], reply_markup=tBTN
                )
                await asyncio.sleep(0.5)
                await callbackQuery.edit_message_caption(
                    caption=tTXT[1], reply_markup=tBTN
                )
                getThumb = await ask(bot_client, chat_id=user_id, text="Send me the new photo...")
                if getThumb and getThumb.photo:
                    await db.set_key(user_id, "thumb", getThumb.photo.file_id)
                    CUSTOM_THUMBNAIL_U.append(user_id)
                    await getThumb.delete()
            elif data == "thumb-":
                if user_id in CUSTOM_THUMBNAIL_U:
                    CUSTOM_THUMBNAIL_U.remove(user_id)
                await db.dlt_key(callbackQuery.message.chat.id, "thumb")

        elif data.startswith("api"):
            current = DATA.get(int(user_id), 0)
            if data == "api":
                if current and current[0]:
                    _, tBTN = await translate(
                        button="SETTINGS['api'][1]", order=121, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
                else:
                    _, tBTN = await translate(
                        button="SETTINGS['api'][0]", order=111, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
            elif data == "api+":
                tTXT, tBTN = await translate(
                    text="SETTINGS['ask']",
                    button="SETTINGS['waitApi']",
                    order=111,
                    lang_code=lang_code,
                )
                await callbackQuery.edit_message_caption(
                    caption=tTXT[0], reply_markup=tBTN
                )
                _, __ = await translate(
                    text="SETTINGS['askApi']", lang_code=lang_code
                )
                await asyncio.sleep(0.5)
                await callbackQuery.edit_message_caption(
                    caption=tTXT[1] + _, reply_markup=tBTN
                )
                getName = await ask(bot_client, chat_id=user_id, text="Send me the API key...")
                if getName and getName.text and getName.text != "/cancel":
                    await db.set_key(user_id, "api", f"{getName.text}"[:60])
                    if current:
                        DATA[user_id][0] = True
                    else:
                        DATA[user_id] = [True, 0, 0]
                    await getName.delete()
            elif data == "api-":
                if user_id in DATA:
                    DATA[user_id][0] = 0
                await db.dlt_key(callbackQuery.message.chat.id, "api")

        elif data.startswith("fname"):
            if settings.DEFAULT_NAME:
                cant, _ = await translate(
                    text="SETTINGS['cant']", lang_code=lang_code
                )
                return await callbackQuery.answer(cant)
            current = DATA.get(int(user_id), 0)
            if data == "fname":
                if current and current[1]:
                    _, tBTN = await translate(
                        button="SETTINGS['fname'][1]", order=121, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
                else:
                    _, tBTN = await translate(
                        button="SETTINGS['fname'][0]", order=111, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
            elif data == "fname+":
                tTXT, tBTN = await translate(
                    text="SETTINGS['ask']",
                    button="SETTINGS['wait']",
                    order=111,
                    lang_code=lang_code,
                )
                await callbackQuery.edit_message_caption(
                    caption=tTXT[0], reply_markup=tBTN
                )
                await asyncio.sleep(0.5)
                await callbackQuery.edit_message_caption(
                    caption=tTXT[1], reply_markup=tBTN
                )
                getName = await ask(bot_client, chat_id=user_id, text="Send me the default filename...")
                if getName and getName.text and getName.text != "/cancel":
                    await db.set_key(user_id, "fname", f"{getName.text}"[:60])
                    if current:
                        DATA[user_id][1] = True
                    else:
                        DATA[user_id] = [0, True, 0]
                    await getName.delete()
            elif data == "fname-":
                if user_id in DATA:
                    DATA[user_id][1] = 0
                await db.dlt_key(callbackQuery.message.chat.id, "fname")

        elif data.startswith("capt"):
            if settings.DEFAULT_CAPT:
                cant, _ = await translate(
                    text="SETTINGS['cant']", lang_code=lang_code
                )
                return await callbackQuery.answer(cant)
            current = DATA.get(int(user_id), 0)
            if data == "capt":
                if current and current[2]:
                    _, tBTN = await translate(
                        button="SETTINGS['capt'][1]", order=121, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
                else:
                    _, tBTN = await translate(
                        button="SETTINGS['capt'][0]", order=111, lang_code=lang_code
                    )
                    return await callbackQuery.message.edit_reply_markup(tBTN)
            elif data == "capt+":
                tTXT, tBTN = await translate(
                    text="SETTINGS['ask']",
                    button="SETTINGS['wait']",
                    order=111,
                    lang_code=lang_code,
                )
                await callbackQuery.edit_message_caption(
                    caption=tTXT[0], reply_markup=tBTN
                )
                await asyncio.sleep(0.5)
                await callbackQuery.edit_message_caption(
                    caption=tTXT[1], reply_markup=tBTN
                )
                getName = await ask(bot_client, chat_id=user_id, text="Send me the default caption...")
                if getName and getName.text and getName.text != "/cancel":
                    await db.set_key(user_id, "capt", f"{getName.text}"[:60])
                    if current:
                        DATA[user_id][2] = True
                    else:
                        DATA[user_id] = [0, 0, True]
                    await getName.delete()
            elif data == "capt-":
                if user_id in DATA:
                    DATA[user_id][2] = 0
                await db.dlt_key(callbackQuery.message.chat.id, "capt")

        if not data.endswith("+"):
            result, _ = await translate(
                text="SETTINGS['result'][1]", lang_code=lang_code
            )
            await callbackQuery.answer(result)
            
        if callbackQuery.message.chat.type == ChatType.PRIVATE:
            await callbackQuery.edit_message_media(InputMediaPhoto(images.WELCOME_PIC))
            tTXT, tBTN = await translate(
                text="HOME['HomeA']",
                lang_code=lang if data.startswith("lang") else lang_code,
                button="HOME['HomeACB']" if callbackQuery.message.chat.id not in dm.ADMINS else "HOME['HomeAdminCB']",
                order=2121 if callbackQuery.message.chat.id not in dm.ADMINS else 21221,
            )
        else:
            tTXT, tBTN = await translate(
                text="HomeG['HomeA']",
                button="HomeG['HomeACB']",
                lang_code=lang if data.startswith("lang") else lang_code,
            )
        return await callbackQuery.edit_message_caption(
            caption=tTXT.format(callbackQuery.from_user.mention, myID[0].mention),
            reply_markup=tBTN,
        )

    except Exception as Error:
        logger.error(f"Error in prefs: {Error}", exc_info=True)



# ------------------------------------------------------------------
# Thumbnail commands - ONE thumbnail system (rule C6). Ported from ZIP
# BOT's plugins/roxybot_thumbnail.py (/addthumb /delthumb /viewthumb),
# now backed by the unified ledger.safebox "thumb" field that the
# settings panel above (dispatch/prefs.py, "^set" callbacks) also reads
# and writes, and that sentinel.thumbcaster.ThumbCaster.thumbName()
# applies to every PDF/archive output.
# ------------------------------------------------------------------

@RoxyBot.on_message(filters.command("addthumb") & filters.private)
async def addthumb_command(client: RoxyBot, message: Message):
    """Add a custom thumbnail - reply to a photo with /addthumb (ZIP BOT, rule C6)."""
    user_id = message.from_user.id
    if not message.reply_to_message or not message.reply_to_message.photo:
        await message.reply_text(
            "\U0001F5BC <b>Add Custom Thumbnail</b>\n\n"
            "<blockquote>Usage: reply to a photo with /addthumb.\n"
            "That photo will be used as the thumbnail for your PDFs and archives.</blockquote>\n\n"
            "\u26a1 <b>PDF & Zip Maker Toolkit Bot</b>"
        )
        return

    photo_file_id = message.reply_to_message.photo.file_id
    if dataBASE.MONGODB_URI:
        await db.set_thumbnail(user_id, photo_file_id)
        if user_id not in CUSTOM_THUMBNAIL_U:
            CUSTOM_THUMBNAIL_U.append(user_id)
    await message.reply_text(
        "\u2705 <b>Thumbnail Saved!</b>\n\n"
        "<blockquote>Commands: /viewthumb to view it, /delthumb to remove it.</blockquote>\n\n"
        "\u26a1 <b>PDF & Zip Maker Toolkit Bot</b>"
    )


@RoxyBot.on_message(filters.command("delthumb") & filters.private)
async def delthumb_command(client: RoxyBot, message: Message):
    """Delete the custom thumbnail (ZIP BOT, rule C6)."""
    user_id = message.from_user.id
    current = await db.get_thumbnail(user_id) if dataBASE.MONGODB_URI else None
    if not current:
        await message.reply_text("\u2139\ufe0f No custom thumbnail set. Use /addthumb to add one.")
        return
    await db.delete_thumbnail(user_id)
    if user_id in CUSTOM_THUMBNAIL_U:
        CUSTOM_THUMBNAIL_U.remove(user_id)
    await message.reply_text("\U0001F5D1 <b>Thumbnail deleted!</b> Default thumbnail will be used now.")


@RoxyBot.on_message(filters.command("viewthumb") & filters.private)
async def viewthumb_command(client: RoxyBot, message: Message):
    """View the current custom thumbnail (ZIP BOT, rule C6)."""
    user_id = message.from_user.id
    thumb_file_id = await db.get_thumbnail(user_id) if dataBASE.MONGODB_URI else None
    if not thumb_file_id:
        await message.reply_text(
            "\u2139\ufe0f No custom thumbnail set. Use /addthumb to add one."
        )
        return
    try:
        await message.reply_photo(
            photo=thumb_file_id,
            caption="\U0001F5BC <b>Your current thumbnail</b>\n\nUsed for your PDF and archive outputs."
        )
    except Exception as e:
        logger.error(f"Error showing thumbnail: {e}")
        await message.reply_text("\u274c Could not load your saved thumbnail. Please set a new one with /addthumb.")


# ------------------------------------------------------------------
# /unzip (Phase 2, rules N3/N4/N8) - saved password vault management
# and the "default unzip format" user setting. Exposed through its own
# dedicated command (/unzippwds) plus settings-panel-style callbacks,
# following the same "ONE system, multiple surfaces" pattern as C6's
# thumbnail commands above.
#
# NOTE (documented, not a vague placeholder): a "🗜 Default unzip format"
# row was intentionally NOT spliced into the existing dynamic settings
# caption above (the `HOME['HomeB']`/`SETTINGS['...']` legacy-dict driven
# text with positional `.format(*args)` calls) - that template's argument
# order is fragile and shared by 17 language files; inserting a new
# positional slot there risks breaking every language's settings page.
# `unzip_format_setting_block()` below is ready to be spliced in by a
# follow-up pass that also updates the matching `HOME_B` string (and its
# 17 translations) with one more `{}` placeholder. Until then, the format
# default is fully functional via the /unzip "Remember my choice" checkbox
# (rule N4) and the two callbacks below - only the *settings-panel row*
# is deferred.
# ------------------------------------------------------------------

@RoxyBot.on_message(filters.command("unzippwds") & filters.private)
async def unzip_passwords_command(client: RoxyBot, message: Message):
    from archive.unzip import passwords as uz_passwords
    user_id = message.from_user.id
    saved = await uz_passwords.list_passwords(user_id) if dataBASE.MONGODB_URI else []
    if not saved:
        await message.reply_text(
            "\u2139\ufe0f You have no saved /unzip passwords yet. They get offered to save right after "
            "you successfully unlock a password-protected archive."
        )
        return
    rows = [[InlineKeyboardButton(f"\U0001F5D1 #{i + 1}", callback_data=f"uzpwd_del_{i}")] for i in range(len(saved))]
    rows.append([InlineKeyboardButton("\U0001F5D1 Clear all", callback_data="uzpwd_clear")])
    _dot = "\u2022"
    masked = "\n".join(f"{i + 1}. {_dot * min(len(p) or 1, 10)}" for i, p in enumerate(saved))
    await message.reply_text(
        f"\U0001F510 <b>Your saved /unzip passwords</b>\n\n<blockquote>{masked}</blockquote>\n\n"
        f"Tap a number to delete it, or clear them all.",
        reply_markup=InlineKeyboardMarkup(rows),
    )


@RoxyBot.on_callback_query(filters.regex(r"^uzpwd_del_(\d+)$"))
async def unzip_pwd_delete_cb(client: RoxyBot, callback_query: CallbackQuery):
    from archive.unzip import passwords as uz_passwords
    idx = int(callback_query.data.split("_")[-1])
    ok = await uz_passwords.delete_password(callback_query.from_user.id, idx)
    await callback_query.answer("\U0001F5D1 Deleted!" if ok else "\u274C Not found.")
    if ok:
        try:
            await callback_query.message.delete()
        except Exception:
            pass


@RoxyBot.on_callback_query(filters.regex("^uzpwd_clear$"))
async def unzip_pwd_clear_cb(client: RoxyBot, callback_query: CallbackQuery):
    from archive.unzip import passwords as uz_passwords
    await uz_passwords.clear_passwords(callback_query.from_user.id)
    await callback_query.answer("\U0001F5D1 All saved passwords cleared!")
    try:
        await callback_query.message.edit_text("\U0001F5D1 All saved /unzip passwords cleared.")
    except Exception:
        pass


@RoxyBot.on_callback_query(filters.regex("^uz_settings_fmt_"))
async def unzip_settings_format_cb(client: RoxyBot, callback_query: CallbackQuery):
    """Default unzip format setting (rule N4/N8)."""
    user_id = callback_query.from_user.id
    action = callback_query.data[len("uz_settings_fmt_"):]
    if action == "clear":
        if dataBASE.MONGODB_URI:
            await db.clear_unzip_format(user_id)
        await callback_query.answer("\u2705 Default unzip format cleared - I'll ask again next time.")
    elif action in ("photo", "document"):
        if dataBASE.MONGODB_URI:
            await db.set_unzip_format(user_id, action)
        await callback_query.answer(f"\u2705 Default unzip format set to {action.title()}.")


async def unzip_format_setting_block(user_id: int) -> tuple:
    """Ready-to-splice helper for a future settings-panel row (see the NOTE
    above). Returns (label_text, [InlineKeyboardButton, ...])."""
    current = await db.get_unzip_format(user_id) if dataBASE.MONGODB_URI else None
    label = f"\U0001F5DC Default unzip format: {current.title() if current else 'Ask every time'}"
    row = [
        InlineKeyboardButton("\U0001F5BC Photo", callback_data="uz_settings_fmt_photo"),
        InlineKeyboardButton("\U0001F4C4 Document", callback_data="uz_settings_fmt_document"),
        InlineKeyboardButton("\u267B\uFE0F", callback_data="uz_settings_fmt_clear"),
    ]
    return label, row

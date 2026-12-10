# ┌─────────────────────────────────────────────────────────────┐
# │                    𕲏𕲏𕲏𕲏•𝔹𝕒𝕤𝕚𝕔ℕ𝕖𝕖𝕕𝔹𝕠𝕥                     │
# │            The Ultimate Telegram PDF & Zip Toolkit             │
# ├─────────────────────────────────────────────────────────────┤
# │        © 2026 RoxyBasicNeedBot. All Rights Reserved.        │
# └─────────────────────────────────────────────────────────────┘

from . import *
from sentinel import *
from core.nexus import settings
file_name = "pdfzip_toolkit_bot/downloader/inline/fallback.py"
from pyrogram.types import (
    InputTextMessageContent,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    InlineQueryResultArticle,
)


async def default_ans(inline_query) -> list:
    try:
        lang_code = await util.getLang(inline_query.from_user.id)
        CHUNK, _ = await util.translate(text="INLINE", lang_code=lang_code)

        # Getting Lang Data..
        BUTTON = CHUNK["lang_b"]
        _lang = {
            langList[lang][
                1
            ]: f"https://t.me/{myID[0].username}?start=-l{lang}-r{inline_query.from_user.id}"
            for lang in langList
        }
        BUTTON.update(_lang)
        BUTTON.update({"♻": "-|refresh"})
        BUTTON = await util.createBUTTON(
            btn=BUTTON, order=int(f"1{((len(BUTTON)-2)//2)*'2'}{(len(BUTTON)-2)%2}1")
        )

        answer = [
            InlineQueryResultArticle(
                title=CHUNK["sear_t"],
                description=CHUNK["sear_d"],
                input_message_content=InputTextMessageContent(CHUNK["sear_d"]),
                reply_markup=InlineKeyboardMarkup(
                    [[
                        InlineKeyboardButton(
                            text=CHUNK["search"], switch_inline_query_current_chat="",)
                    ]]
                ),
            ),
            InlineQueryResultArticle(
                title=CHUNK["lang_t"],
                reply_markup=BUTTON,
                description=CHUNK["lang_d"],
                input_message_content=InputTextMessageContent(CHUNK["lang_d"]),
            ),
            InlineQueryResultArticle(
                title=CHUNK["refer_t"],
                description=CHUNK["refer_d"],
                input_message_content=InputTextMessageContent(
                    f"[@{myID[0].username}](https://t.me/{myID[0].username}?start=-r{inline_query.from_user.id})",
                    disable_web_page_preview=True,
                ),
            ),
            InlineQueryResultArticle(
                title="🌟SOURCE CODE 🌟",
                description="About Source Code..",
                input_message_content=InputTextMessageContent(
                    f"{settings.SOURCE_CODE}",
                    disable_web_page_preview=True,
                ),
            ),
        ]

        return answer
    except Exception as e:
        logger.error("🐞 %s: %s" % (file_name, e), exc_info=True)


async def search(inline_query) -> list:
    try:
        lang_code = await util.getLang(inline_query.from_user.id)
        CHUNK, _ = await util.translate(text="INLINE", lang_code=lang_code)

        answer = [
            InlineQueryResultArticle(
                title=CHUNK["sear_t"],
                description=CHUNK["sear_d"],
                input_message_content=InputTextMessageContent(CHUNK["sear_d"]),
                reply_markup=InlineKeyboardMarkup(
                    [[
                        InlineKeyboardButton(text=CHUNK["search"],
                            switch_inline_query_current_chat=f"{inline_query.query.split('|')[1]}",)
                    ]]
                ),
            )
        ]

        return answer
    except Exception as e:
        logger.error("🐞 %s: %s" % (file_name, e), exc_info=True)

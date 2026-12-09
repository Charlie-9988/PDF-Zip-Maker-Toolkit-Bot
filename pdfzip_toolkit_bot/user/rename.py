# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /rename - unified (rule C15)                                 │
# ├─────────────────────────────────────────────────────────────┤
# │  ZIP BOT's plugins/roxybot_rename.py was a 13-line stub noting │
# │  rename was folded into /create (archive/create_flow.py's      │
# │  "waiting_name" step already asks for the archive name - no     │
# │  separate command needed there). PDF BOT's real rename engine   │
# │  is dispatch/reactor/ops/pdf_rename.py (now pdftools/reactor/  │
# │  ops/pdf_rename.py), triggered from the PDF inline keyboard.    │
# │  This command is the ONE user-facing /rename entry point: it    │
# │  routes to the PDF rename op when replying to a PDF, and        │
# │  otherwise explains how to set a default filename pattern via   │
# │  the settings panel (DEFAULT_NAME / "fname", rule C15).          │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message


@RoxyBot.on_message(filters.command("rename") & filters.private, group=0)
async def rename_command(client: RoxyBot, message: Message):
    if message.reply_to_message and message.reply_to_message.document and (
        message.reply_to_message.document.file_name or ""
    ).lower().endswith(".pdf"):
        await message.reply_text(
            "✏️ <b>Rename this PDF</b>\n\n"
            "<blockquote>Open the PDF tools menu on that file (it appears automatically when a PDF "
            "is sent) and tap <b>Rename</b> there.</blockquote>"
        )
        return

    await message.reply_text(
        "✏️ <b>Rename</b>\n\n"
        "<blockquote>• For a <b>PDF</b>: reply to it with /rename, or use the Rename button in its "
        "PDF tools menu.\n"
        "• For an <b>archive</b>: the name is asked during /create (Step 2).\n"
        "• To set a <b>default filename pattern</b> for every output, open your settings panel "
        "(use the Settings button from /start) and set your default filename / caption."
        "</blockquote>"
    )

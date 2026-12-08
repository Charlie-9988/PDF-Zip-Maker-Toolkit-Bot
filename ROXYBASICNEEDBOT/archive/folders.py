# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   /folder - folder-structure mode (ONLY-ZIP-BOT feature A8)   │
# ├─────────────────────────────────────────────────────────────┤
# │  Ported from: ZIP BOT plugins/roxybot_folders.py (unchanged    │
# │  logic, relocated into the archive/ package).                 │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                            │
# └─────────────────────────────────────────────────────────────┘

import os
import re
from pyrogram import Client as RoxyBot, filters
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery

folder_structure = {}   # {user_id: {file_path: folder_path, "_current": folder_path}}
folder_mode = {}        # {user_id: True/False}


def sanitize_folder_name(name: str) -> str:
    name = re.sub(r'[<>:"/\\|?*]', '', name)
    name = name.strip('. ')
    return name[:50] if name else "Folder"


def parse_folder_from_caption(caption: str) -> str:
    """
    Parse folder path from caption. Supports:
    /folder/subfolder/filename, folder/subfolder/filename,
    [Folder] filename, {Folder} filename
    """
    if not caption:
        return ""
    caption = caption.strip()
    if '/' in caption:
        parts = caption.split('/')
        if len(parts) > 1:
            folder_path = '/'.join(parts[:-1]) if '.' in parts[-1] else caption
            return folder_path.strip('/')
    bracket_match = re.match(r'\[([^\]]+)\]', caption)
    if bracket_match:
        return bracket_match.group(1).strip()
    brace_match = re.match(r'\{([^}]+)\}', caption)
    if brace_match:
        return brace_match.group(1).strip()
    return ""


def _menu_text(user_id: int) -> str:
    current_folder = folder_structure.get(user_id, {}).get("_current", "")
    is_enabled = folder_mode.get(user_id, False)
    status_emoji = "✅" if is_enabled else "❌"
    status_text = "Enabled" if is_enabled else "Disabled"
    text = f"📁 <b>Folder Structure Mode</b>\n\n{status_emoji} Status: {status_text}\n"
    if current_folder:
        text += f"📂 Current Folder: <code>{current_folder}/</code>\n"
    text += "\nWith folder mode, your archive will preserve folder structure!\n\n⚡ <b>PDF & Zip Maker Toolkit Bot</b>"
    return text


def _menu_keyboard(user_id: int) -> InlineKeyboardMarkup:
    is_enabled = folder_mode.get(user_id, False)
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Enable" if not is_enabled else "❌ Disable", callback_data="roxybot_folder_toggle")],
        [InlineKeyboardButton("📂 View Structure", callback_data="roxybot_folder_view"),
         InlineKeyboardButton("🗑️ Clear All", callback_data="roxybot_folder_clear")],
        [InlineKeyboardButton("❓ How to Use", callback_data="roxybot_folder_help")],
    ])


@RoxyBot.on_message(filters.command("folder") & filters.private)
async def folder_command(client: RoxyBot, message: Message):
    user_id = message.from_user.id
    parts = message.text.split(maxsplit=1)
    if len(parts) > 1:
        folder_name = sanitize_folder_name(parts[1])
        folder_structure.setdefault(user_id, {})["_current"] = folder_name
        folder_mode[user_id] = True
        await message.reply_text(
            f"📁 <b>Folder Set:</b> <code>{folder_name}</code>\n\n"
            f"All files you send now will be placed in: <code>{folder_name}/</code>\n\nUse /folder again to see options."
        )
        return
    await message.reply_text(_menu_text(user_id), reply_markup=_menu_keyboard(user_id))


@RoxyBot.on_callback_query(filters.regex("^roxybot_folder_"))
async def folder_callback(client: RoxyBot, callback_query: CallbackQuery):
    user_id = callback_query.from_user.id
    data = callback_query.data

    if data == "roxybot_folder_toggle":
        folder_mode[user_id] = not folder_mode.get(user_id, False)
        await callback_query.answer("✅ Folder mode enabled!" if folder_mode[user_id] else "❌ Folder mode disabled!")
        await callback_query.message.edit_text(_menu_text(user_id), reply_markup=_menu_keyboard(user_id))

    elif data == "roxybot_folder_view":
        await callback_query.answer("📂 Viewing...")
        structure = folder_structure.get(user_id, {})
        if not structure or (len(structure) == 1 and "_current" in structure):
            text = "📂 <b>Folder Structure</b>\n\n❌ No folder structure yet!\n\nSend files with captions like:\n<code>[Photos] image.jpg</code>\n<code>/Documents/Work/file.pdf</code>"
        else:
            folders = {}
            for file_path, folder in structure.items():
                if file_path == "_current":
                    continue
                folders.setdefault(folder, []).append(os.path.basename(file_path))
            text = "📂 <b>Folder Structure</b>\n\n"
            for folder, files in folders.items():
                text += f"📁 <b>{folder}/</b>\n"
                for f in files[:5]:
                    text += f"   └ <code>{f[:25]}</code>\n"
                if len(files) > 5:
                    text += f"   └ ... and {len(files) - 5} more\n"
                text += "\n"
        await callback_query.message.edit_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="roxybot_folder_back")]]))

    elif data == "roxybot_folder_clear":
        folder_structure[user_id] = {}
        await callback_query.answer("🗑️ Folder structure cleared!")
        await callback_query.message.edit_text(_menu_text(user_id), reply_markup=_menu_keyboard(user_id))

    elif data == "roxybot_folder_help":
        await callback_query.answer("❓ Showing help...")
        help_text = (
            "❓ <b>How to Use Folder Mode</b>\n\n"
            "<b>Method 1:</b> Command\n<code>/folder Photos</code>\n\n"
            "<b>Method 2:</b> Caption\n"
            "<code>[Photos] sunset.jpg</code>\n<code>{Documents} report.pdf</code>\n<code>/Work/Projects/file.txt</code>\n\n"
            "<b>Method 3:</b> Subfolders\n<code>/folder Photos/Summer</code>\n\n"
            "When you create an archive, the folder structure is preserved!"
        )
        await callback_query.message.edit_text(help_text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="roxybot_folder_back")]]))

    elif data == "roxybot_folder_back":
        await callback_query.answer("🔙 Back...")
        await callback_query.message.edit_text(_menu_text(user_id), reply_markup=_menu_keyboard(user_id))


def get_file_folder(user_id: int, file_path: str, caption: str = None) -> str:
    """Priority: folder from caption > current folder set by /folder > root."""
    if not folder_mode.get(user_id, False):
        return ""
    if caption:
        folder = parse_folder_from_caption(caption)
        if folder:
            folder_structure.setdefault(user_id, {})[file_path] = folder
            return folder
    current = folder_structure.get(user_id, {}).get("_current", "")
    if current:
        folder_structure.setdefault(user_id, {})[file_path] = current
    return current


def get_folder_structure(user_id: int) -> dict:
    structure = folder_structure.get(user_id, {})
    return {k: v for k, v in structure.items() if k != "_current"}

# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │        Unified command registry (rule C17)                    │
# ├─────────────────────────────────────────────────────────────┤
# │  Used by text-input state handlers (archive /create flow,     │
# │  PDF prefs, textcraft, /unzip's password/filter/rename text    │
# │  prompts, ...) to avoid swallowing a real command as free      │
# │  text input.                                                   │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

from pyrogram import filters


class CommandRegistry:
    ALL_COMMANDS = [
        'start', 'help', 'lang', 'cancel', 'refresh', 'clear', 'reset', 'delete',
        'create', 'unzip', 'unzippwds', 'files', 'folder', 'rename', 'addthumb', 'delthumb', 'viewthumb',
        'share', 'mylinks', 'txt2pdf', 'hd', 'beta', 'donate', 'analyse', 'check',
        'stats', 'dashboard', 'admin', 'panel', 'report', 'cast', 'send',
        'ban', 'unban', 'stop', 'set',
        'id', 'ping', 'pdfinfo',
    ]

    @classmethod
    def get_command_filter(cls):
        return filters.command(cls.ALL_COMMANDS)

    @classmethod
    def get_non_command_filter(cls):
        return ~filters.command(cls.ALL_COMMANDS)

    @classmethod
    def get_command_list(cls):
        return cls.ALL_COMMANDS.copy()


def get_command_filter():
    return CommandRegistry.get_command_filter()


def get_non_command_filter():
    return CommandRegistry.get_non_command_filter()


def get_command_list():
    return CommandRegistry.get_command_list()

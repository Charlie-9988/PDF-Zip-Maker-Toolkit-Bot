# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Deferred handler registration for explicitly-imported      │
# │   (non-plugin) modules.                                     │
# ├─────────────────────────────────────────────────────────────┤
# │  WHY THIS EXISTS: @RoxyBot.on_message/@RoxyBot.on_callback_ │
# │  query used at CLASS level (the style every module in this   │
# │  repo uses) does NOT add the handler to the dispatcher - it  │
# │  only appends (handler, group) to the function's             │
# │  `func.handlers` attribute. Pyrogram/Kurigram consume that   │
# │  attribute in EXACTLY ONE place: Client.load_plugins(), for  │
# │  modules under `plugins={"root": ...}`. This app only scans  │
# │  "pdftools", so every handler outside it (user/, sentinel/,  │
# │  admin/, archive/, downloader/, ...) was silently never      │
# │  registered - the bot booted cleanly but ignored /start and  │
# │  everything else. This helper wires those pending handlers   │
# │  into the dispatcher after the explicit import block.        │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                          │
# └─────────────────────────────────────────────────────────────┘

import sys
from pyrogram.handlers.handler import Handler
from tracer import logger


def register_deferred_handlers(client) -> int:
    """Register every class-decorated handler pending on imported modules.

    Scans sys.modules for functions carrying `func.handlers` (the classlevel
    decorator stash) and calls client.add_handler() for each entry that is
    not already in the dispatcher (identity-deduped, so handlers already
    registered by load_plugins() are never added twice).

    Returns the number of newly registered handlers.
    """
    already = {
        id(handler)
        for group_handlers in client.dispatcher.groups.values()
        for handler in group_handlers
    }
    registered = 0

    for module in list(sys.modules.values()):
        if module is None:
            continue
        filename = getattr(module, "__file__", None)
        if not filename:
            continue
        # Only first-party code: skip stdlib / site-packages.
        if "site-packages" in filename or "dist-packages" in filename:
            continue
        try:
            attrs = vars(module)
        except TypeError:
            continue

        for attr in attrs.values():
            try:
                pending = getattr(attr, "handlers", None)
            except Exception:
                # e.g. ctypes LibraryLoader.__getattr__ tries to dlopen
                # any unknown attribute name - not our handlers stash.
                continue
            if not isinstance(pending, (list, tuple)):
                continue
            for item in pending:
                if not (isinstance(item, (list, tuple)) and len(item) == 2):
                    continue
                handler, group = item
                if not isinstance(handler, Handler) or not isinstance(group, int):
                    continue
                if id(handler) in already:
                    continue
                client.add_handler(handler, group)
                already.add(id(handler))
                registered += 1
                logger.info(
                    '[%s] [DEFER] %s("%s") in group %s from "%s"',
                    getattr(client, "name", "bot"),
                    type(handler).__name__,
                    getattr(attr, "__name__", "?"),
                    group,
                    getattr(module, "__name__", "?"),
                )

    # load_plugins() has no dedupe: a decorated function re-exported under
    # two names inside the plugin root gets added twice (same object). Same
    # group = second never fires; DIFFERENT groups = callback would run
    # twice per update. Drop exact-object duplicates, keeping the first.
    removed = 0
    for group_id, group_handlers in list(client.dispatcher.groups.items()):
        seen = set()
        unique = []
        for handler in group_handlers:
            if id(handler) in seen:
                removed += 1
                continue
            seen.add(id(handler))
            unique.append(handler)
        if removed:
            client.dispatcher.groups[group_id] = unique
    if removed:
        logger.warning(f"Removed {removed} duplicate handler registration(s)")
        client.dispatcher.groups = dict(sorted(client.dispatcher.groups.items()))

    return registered

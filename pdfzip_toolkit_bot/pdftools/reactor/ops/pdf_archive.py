# ┌─────────────────────────────────────────────────────────────┐
# │                    𝗗𝗗𝗗𝗗•𝗙𝗮𝗸𝗮𝗹𝗸ℕ𝗮𝗙𝗴𝗵𝗴                     │
# │            The Ultimate Telegram PDF & Zip Toolkit             │
# ├─────────────────────────────────────────────────────────────┤
# │        © 2026 RoxyBasicNeedBot. All Rights Reserved.        │
# ├─────────────────────────────────────────────────────────────┤
# │  Phase 2 fix (rule C12): this file used to build the ZIP/TAR  │
# │  with shutil.make_archive() directly. It now routes through   │
# │  the SAME shared archive engine used by /create and /unzip's  │
# │  "send as new archive" option (archive/engine.py's new         │
# │  create_archive_from_dir() helper) instead of a second,        │
# │  ad-hoc archiving implementation.                               │
# └─────────────────────────────────────────────────────────────┘

import os
import shutil
import fitz
from tracer import tracer
from sentinel import *
from archive.engine import engine as archive_engine


async def zipTarPDF(
    input_file: str, cDIR: str, callbackQuery, dlMSG, imageList: list, text: str
) -> (bool, str):
    """Render selected PDF pages to JPGs and bundle them into a ZIP or TAR
    archive via the shared archive engine (rule C12)."""
    try:
        cancel = await util.createBUTTON(btn=text["_cancelCB"])
        canceled = await util.createBUTTON(btn=text["_canceledCB"])
        completed = await util.createBUTTON(btn=text["_completed"])

        fileType = "zip" if callbackQuery.data.startswith("#p2img|zip") else "tar"

        with fitz.open(input_file) as doc:
            directory = f"{cDIR}/pgs"
            os.mkdir(directory)
            number_of_pages = doc.page_count
            if callbackQuery.data.endswith("A") and number_of_pages <= 50:
                imageList = list(range(1, number_of_pages + 1))
            elif callbackQuery.data.endswith("A"):
                imageList = list(range(1, 50))

            await dlMSG.edit(
                text=text["_total"].format(len(imageList)), reply_markup=cancel
            )
            mat = fitz.Matrix(2, 2)
            convertedPages = 0

            for i in imageList:
                page = doc.load_page(i - 1)
                pix = page.get_pixmap(matrix=mat)
                convertedPages += 1
                if convertedPages % 5 == 0:
                    await dlMSG.edit(
                        text="`processing {}/{}` 😎".format(
                            convertedPages, len(imageList)
                        ),
                        reply_markup=cancel,
                    )
                    if not await work.work(callbackQuery, "check", False):
                        await dlMSG.edit(
                            text=text["_canceledAT"].format(
                                convertedPages, len(imageList)
                            ),
                            reply_markup=canceled,
                        )
                        # "finished" makes mainboard stop here (and, since this
                        # runs under p2img|zip/tar, keeps dlMSG) instead of
                        # trying to upload the Message object it would return.
                        return "finished", "finished"
                pix.save(f"{cDIR}/pgs/{i}.jpg", jpg_quality=85)

            # Phase 2 (rule C12): build the ZIP/TAR through the ONE shared
            # archive engine instead of calling shutil.make_archive() here.
            output_base = f"{cDIR}/zipORtar"
            path = await archive_engine.create_archive_from_dir(directory, output_base, fileType)

        return True, path

    except Exception as e:
        shutil.rmtree(f"{cDIR}/pgs", ignore_errors=True)
        logger.error(f"🐞 Error: {e}", exc_info=True)
        return False, str(e)

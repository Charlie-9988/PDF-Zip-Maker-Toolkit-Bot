# ┌─────────────────────────────────────────────────────────────┐
# │                    𕲏𕲏𕲏𕲏•𝔹𝕒𝕤𝕚𝕔ℕ𝕖𝕖𝕕𝔹𝕠𝕥                     │
# │            The Ultimate Telegram PDF & Zip Toolkit             │
# ├─────────────────────────────────────────────────────────────┤
# │        © 2026 RoxyBasicNeedBot. All Rights Reserved.        │
# └─────────────────────────────────────────────────────────────┘

import os

import fitz
from PIL import Image
from tracer import logger
from sentinel.dialogstream import ask as conversation_ask
from pyrogram.types import ForceReply

# Image extensions accepted for the image-watermark input
_IMAGE_EXTS = (".png", ".jpeg", ".jpg")


async def askWatermark(bot, callbackQuery, question: str, data: str) -> (bool, list):
    """Ask the user for the watermark content.

    Returns (notExit, payload):
      - txt type: (True, <text>)            / (False, None) on cancel
      - img/pdf type: (True, [file_size, file_id]) / (False, None) on cancel
    """
    try:
        while True:
            watermark = await conversation_ask(
                bot,
                chat_id=callbackQuery.from_user.id,
                text=question,
                filters=None,
                reply_to_message_id=callbackQuery.message.id,
                reply_markup=ForceReply(True, "Enter Watermark Text..")
                if data.startswith("wa|txt")
                else None,
            )
            if watermark is None:
                # conversation timed out with no reply
                return False, None
            if watermark.text == "/exit":
                return False, None
            elif data.startswith("wa|img") and (
                watermark.document or watermark.photo
            ):
                if watermark.document:
                    ext = os.path.splitext(watermark.document.file_name or "")[1].lower()
                    if ext not in _IMAGE_EXTS:
                        continue
                return True, [
                    (watermark.document or watermark.photo).file_size,
                    (watermark.document or watermark.photo).file_id,
                ]
            elif data.startswith("wa|pdf") and watermark.document:
                ext = os.path.splitext(watermark.document.file_name or "")[1].lower()
                if ext == ".pdf":
                    return True, [
                        watermark.document.file_size,
                        watermark.document.file_id,
                    ]
            elif data.startswith("wa|txt") and watermark.text:
                return True, watermark.text
    except Exception as e:
        logger.error(f"🐞 Error: {e}", exc_info=True)
        return False, None


async def get_color_by_name(COLOR_CODE):
    color_codes = {
        "R": (255, 0, 0),
        "G": (0, 255, 0),
        "N": (0, 0, 255),
        "Y": (255, 255, 0),
        "O": (255, 165, 0),
        "V": (238, 130, 238),
        "C": (165, 62, 62),
        "B": (0, 0, 0),
        "W": (255, 255, 255),
    }
    return color_codes.get(COLOR_CODE, (0, 0, 0))


async def get_position(pg_width, pg_height, text_width, position):
    bottomLeft = {
        "T": [int((pg_width - text_width) / 2), int(pg_height / 20)],
        "M": [int((pg_width - text_width) / 2), int((pg_height - pg_height / 20) / 2)],
        "B": [int((pg_width - text_width) / 2), int(pg_height - pg_height / 20)],
    }
    return bottomLeft[position][0], bottomLeft[position][1]


async def add_text_watermark(
    input_file, output_file, watermark_text, opacity, position, color
):
    try:
        COLOR_CODE = await get_color_by_name(color)
        # Open PDF file
        with fitz.open(input_file) as pdf:
            for page in pdf:

                font = fitz.Font(fontname="tiit")
                text_width = font.text_length(
                    watermark_text, fontsize=int(page.bound().height // 20)
                )

                tw = fitz.TextWriter(
                    page.rect, opacity=int(opacity) / 10, color=COLOR_CODE
                )
                txt_bottom, txt_left = await get_position(
                    pg_width=page.bound().width,
                    pg_height=page.bound().height,
                    text_width=text_width,
                    position=position[-1],
                )

                tw.append(
                    (txt_bottom, txt_left),
                    watermark_text,
                    fontsize=int(page.bound().height // 20),
                    font=font,
                )
                tw.write_text(page)

            pdf.save(output_file)
        return True, output_file
    except Exception as e:
        logger.error(f"1️⃣ 🐞 Error: {e}", exc_info=True)
        return False, str(e)


async def add_image_watermark(input_file, output_file, wa_file, opacity, position):
    """Stamp the watermark image (wa_file) onto every page of input_file.

    opacity: "o01".."o10" (10%..100%). position: "pT"/"pM"/"pB".
    Returns (True, output_file) or (False, error_message).
    """
    try:
        # Opacity encoding: o01 = 10%, ..., o10 = 100%
        try:
            percent = max(10, min(100, int(str(opacity).lstrip("oO")) * 10))
        except (TypeError, ValueError):
            percent = 100

        pos = str(position)[-1].upper()  # T / M / B
        proc_path = f"{wa_file}.watermark.png"

        with Image.open(wa_file) as wa:
            wa = wa.convert("RGBA")
            # Make near-white background pixels transparent so only the
            # actual watermark artwork shows on the page.
            new_data = []
            for item in wa.getdata():
                if (
                    item[0] in range(200, 256)
                    and item[1] in range(200, 256)
                    and item[2] in range(200, 256)
                ):
                    new_data.append((255, 255, 255, 0))
                else:
                    new_data.append(item)
            wa.putdata(new_data)
            # Apply the chosen opacity to the alpha channel
            if percent < 100:
                alpha = wa.getchannel("A").point(lambda a: a * percent // 100)
                wa.putalpha(alpha)
            wa.save(proc_path, "PNG")

        img_w, img_h = Image.open(proc_path).size

        with fitz.open(input_file) as pdf:
            for page in pdf:
                r = page.rect
                # Watermark spans 70% of the page width, aspect preserved
                target_w = r.width * 0.7
                target_h = target_w * (img_h / img_w) if img_w else target_w
                if target_h > r.height * 0.7:
                    target_h = r.height * 0.7
                    target_w = target_h * (img_w / img_h) if img_h else target_w
                x0 = (r.width - target_w) / 2
                if pos == "T":
                    y0 = r.height * 0.05
                elif pos == "B":
                    y0 = r.height - target_h - r.height * 0.05
                else:  # M - middle
                    y0 = (r.height - target_h) / 2
                page.insert_image(
                    fitz.Rect(x0, y0, x0 + target_w, y0 + target_h),
                    stream=open(proc_path, "rb").read(),
                    keep_proportion=True,
                    overlay=True,
                )
            pdf.save(output_file)
        return True, output_file
    except Exception as e:
        logger.error(f"2️⃣ 🐞 Error: {e}", exc_info=True)
        return False, str(e)


async def watermarkPDF(
    input_file: str, cDIR: str, callbackQuery, watermark, text
) -> (bool, str):
    try:
        output_path = f"{cDIR}/outPut.pdf"

        if callbackQuery.data.startswith("#wa|txt"):
            __, _type, _opacity, _position, _color = callbackQuery.data.split("|")
        else:
            __, _type, _opacity, _position = callbackQuery.data.split("|")
            _color = None

        # edit text
        if _type == "txt":
            success, output_file = await add_text_watermark(
                input_file=input_file,
                output_file=output_path,
                watermark_text=watermark,
                opacity=_opacity[-2:],
                position=_position,
                color=_color,
            )
            if not success:
                return False, output_file
            return True, output_file

        # image / pdf watermark: watermark is [file_size, file_id]
        if not (isinstance(watermark, (list, tuple)) and len(watermark) == 2):
            return False, text or "No watermark file was provided."

        client = getattr(callbackQuery.message, "_client", None)
        if client is None:
            return False, "Unable to download the watermark file."

        src_path = f"{cDIR}/wa_source"
        await client.download_media(message=watermark[1], file_name=src_path)

        if _type == "pdf":
            # Render the first page of the watermark PDF to a transparent PNG
            wa_png = f"{cDIR}/wa_rendered.png"
            with fitz.open(src_path) as wa_doc:
                if wa_doc.page_count < 1:
                    return False, "The watermark PDF has no pages."
                wa_doc[0].get_pixmap(alpha=True).save(wa_png)
            wa_file = wa_png
        else:
            wa_file = src_path

        success, output_file = await add_image_watermark(
            input_file=input_file,
            output_file=output_path,
            wa_file=wa_file,
            opacity=_opacity,
            position=_position,
        )
        if not success:
            return False, output_file
        return True, output_file
    except Exception as e:
        logger.error(f"3️⃣ 🐞 Error: {e}", exc_info=True)
        return False, str(e)

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0ea5e9,50:8b5cf6,100:ec4899&height=120&section=header&text=Operations Guide&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Operations Guide header" />

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# 📖 PDF & Zip Maker Toolkit Bot — Complete 43-Operation Catalog

<div align="center">
<h3>Exhaustive technical reference for every PDF-manipulation tool, plus the archive and /unzip engines</h3>
</div>

Adapted from the original PDF BOT `docs/OPERATIONS_GUIDE.md`, updated for the merged bot
(43 confirmed operation files — see [`MERGE_REPORT.md`](../MERGE_REPORT.md) for the exact count
reconciliation against the original "44+" figure).

## Quick navigation

- [1. Document Assembly & Restructuring](#1-document-assembly--restructuring)
- [2. Multi-Format Conversions & Extraction](#2-multi-format-conversions--extraction)
- [3. Security, Anonymization & Integrity](#3-security-anonymization--integrity)
- [4. Optical Enhancements, OCR & Filters](#4-optical-enhancements-ocr--filters)
- [5. Annotations, Branding & Dynamic Elements](#5-annotations-branding--dynamic-elements)
- [6. Academic Discovery & Specialized Engines](#6-academic-discovery--specialized-engines)
- [7. Archive Creation & /unzip Extraction (new in this merge)](#7-archive-creation--unzip-extraction-new-in-this-merge)

## 1. Document Assembly & Restructuring

| File | Callback | What it does |
|---|---|---|
| `pdf_merge.py` | `#merge` | Sequentially merges 2+ PDFs via PyMuPDF `fitz.insert_pdf`. |
| `pdf_split.py` | `#split` | Single page / ranges / comma-separated pages / odd-even. |
| `pdf_combine.py` | `#combine` | Concatenates distinct documents into an indexed portfolio. |
| `pdf_deletepage.py` | `#deletepg` | Removes pages/ranges, repairs gaps. |
| `pdf_extract.py` | `#extract` | Extracts selected pages/figures into a standalone PDF. |
| `pdf_rotate.py` | `#rot` | 90°/180°/270°, all or selected pages. |
| `pdf_2in1.py` / `pdf_2in1h.py` | `#2in1` / `#2in1h` | 2 pages per sheet, vertical/horizontal. |
| `pdf_3in1.py` / `pdf_3in1h.py` | `#3in1` / `#3in1h` | 3 pages per sheet, vertical/horizontal. |
| `pdf_format.py` | `#format` | A3/A4/A5/Letter/Legal/Tabloid + N-Up layouts. |
| `pdf_zoom.py` | `#zoom` | Rescale content margins 50%-150%. |

## 2. Multi-Format Conversions & Extraction

| File | Callback | Engine | What it does |
|---|---|---|---|
| `pdf_to_word.py` | `#pdf2word` | pdf2docx + LibreOffice | Editable `.docx`. |
| `pdf_to_excel.py` | `#pdf2excel` | pdfplumber + openpyxl | Tables into `.xlsx`. |
| `pdf_to_ppt.py` | `#pdf2ppt` | python-pptx | Editable `.pptx`. |
| `pdf_to_images.py` | `#pdf2img` | PyMuPDF | PNG/JPEG, individual/ZIP/TAR. |
| `pdf_text.py` | `#pdf2txt` | PyMuPDF | Plain text / HTML / JSON. |
| `pdf_rename.py` | `#rename` | — | Clean new filename, correct MIME. |

## 3. Security, Anonymization & Integrity

| File | Callback | What it does |
|---|---|---|
| `pdf_redact.py` | `#redact` | Irreversibly blacks out sensitive text; underlying stream destroyed. |
| `pdf_metadata.py` | `#metadata` | View/wipe/set Author, Producer, Dates. |
| `pdf_encrypt.py` | `#encrypt` | 128/256-bit AES, user + owner password. |
| `pdf_decrypt.py` | `#decrypt` | Strips password restrictions with the right key. |
| `pdf_flatten.py` | `#flatten` | Freezes form fields into vector art. |
| `pdf_striplinks.py` | `#striplinks` | Removes URLs/tracking links. |

## 4. Optical Enhancements, OCR & Filters

| File | Callback | Engine | What it does |
|---|---|---|---|
| `pdf_ocr.py` | `#ocr` | tesseract-ocr + ocrmypdf | Searchable text layer behind scans. |
| `pdf_compress.py` | `#compress` | Ghostscript | Low/Medium/High profiles with size-saved %. |
| `pdf_bw.py` | `#bw` | — | Desaturate to grayscale. |
| `pdf_invert.py` | `#invert` | — | Dark-mode luminosity inversion. |
| `pdf_saturate.py` | `#saturate` | — | Deepen ink, brighten scans. |
| `pdf_preview.py` | `#preview` | — | Contact-sheet thumbnail grid. |
| `pdf_draw.py` | `#draw` | — | Annotation boxes + pencil-sketch filter. |

## 5. Annotations, Branding & Dynamic Elements

| File | Callback | What it does |
|---|---|---|
| `pdf_watermark.py` | `#watermark` | Text/image/PDF, opacity, alignment. |
| `pdf_watermark45.py` | `#watermark45` | Diagonal security watermark. |
| `pdf_pagenum.py` | `#pagenum` | Page X / X of Y / Roman numerals. |
| `pdf_header.py` / `pdf_footer.py` | `#header` / `#footer` | Persistent banner text. |
| `pdf_qr.py` | `#qr` | Scannable QR code stamp. |
| `pdf_stamp.py` | `#stamp` | 14 stamps x 6 colors. |
| `pdf_sign.py` | `#sign` | Signature image/approval block. |
| `pdf_bookmarks.py` | `#bookmarks` | Extract/edit/build TOC bookmarks. |
| `pdf_archive.py` | `#archive` | Bundles into ZIP/TAR via the shared archive engine. |

## 6. Academic Discovery & Specialized Engines

| Component | What it does |
|---|---|
| `downloader/bibliosearch/` | LibGen mirror search (title/author/ISBN/MD5) with Cloudflare bypass. |
| `pdftools/textcraft/` (`/txt2pdf`) | Interactive PDF-composition wizard with RTL reshaping. |
| `pdf_message.py` (`#msg2pdf`) | Chat transcripts rendered as clean PDFs. |
| `downloader/webnab.py` | Web/Drive URL ingestion via `pdfkit`. |

## 7. Archive Creation & `/unzip` Extraction (new in this merge)

| Component | What it does |
|---|---|
| `archive/engine.py` | ONE shared ZIP/TAR/TAR.GZ/7z engine with AES encryption. |
| `archive/create_flow.py` | The `/create` guided flow. |
| `archive/unzip/engine.py` | ONE extraction engine for 11 archive-type families. |
| `archive/unzip/safety.py` | Zip-slip / zip-bomb protection, configurable limits. |
| `archive/unzip/delivery.py` | Photo/Document delivery, albums, thumbnails, parallel uploads. |

See [README.md → Advanced Unzip](../README.md#b-advanced-unzip-extractor-unzip) for the full
user-facing walkthrough.

<div align="center">

<img src="../assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](../README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>

FROM python:3.11-bookworm

# Global file-processing workspace (kept from PDF BOT)
RUN mkdir /pdf && chmod 777 /pdf

WORKDIR /app

# System packages needed by BOTH source bots (rule C18 / F):
#   ghostscript, tesseract-ocr(+eng), libreoffice, wkhtmltopdf, ocrmypdf,
#   libmagic1           -> PDF BOT (compression / OCR / office conversion)
#   p7zip-full, unrar, libarchive-dev, ffmpeg -> ZIP BOT archive engine +
#                                                 Phase-2 /unzip extractor
#
# NOTE: `unrar` (the RAR/RAR5 + password extractor used by rarfile) is in
# Debian's *non-free* component, which python:3.11-bookworm does not enable.
# Without the step below apt fails with:
#   "Package 'unrar' has no installation candidate"
# The first RUN adds `contrib non-free` to the apt sources (bookworm uses the
# deb822 file /etc/apt/sources.list.d/debian.sources; the sources.list branch
# covers older/legacy base images).
RUN if [ -f /etc/apt/sources.list.d/debian.sources ]; then \
        sed -i 's/^Components: main$/Components: main contrib non-free/' \
            /etc/apt/sources.list.d/debian.sources; \
    fi && \
    if [ -f /etc/apt/sources.list ]; then \
        sed -i -E '/^deb / s/ main$/ main contrib non-free/' /etc/apt/sources.list; \
    fi

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        ocrmypdf \
        wkhtmltopdf \
        ghostscript \
        tesseract-ocr \
        tesseract-ocr-eng \
        libreoffice-nogui \
        libmagic1 \
        p7zip-full \
        unrar \
        libarchive-dev \
        libarchive13 \
        ffmpeg \
        tree && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x start.sh

# PYTHONPATH includes the package dir itself so the flat-module imports used
# throughout both source bots (e.g. "from core.nexus import settings",
# "from tracer import logger") keep working unchanged after the merge.
ENV PYTHONPATH="/app:/app/pdfzip_toolkit_bot"

CMD ["/bin/bash", "start.sh"]

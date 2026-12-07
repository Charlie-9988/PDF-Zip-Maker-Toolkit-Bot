FROM python:3.11-bookworm

# Global file-processing workspace (kept from PDF BOT)
RUN mkdir /pdf && chmod 777 /pdf

WORKDIR /app

# System packages needed by BOTH source bots (rule C18 / F):
#   ghostscript, tesseract-ocr(+eng), libreoffice, wkhtmltopdf, ocrmypdf,
#   libmagic1           -> PDF BOT (compression / OCR / office conversion)
#   p7zip-full, unrar, libarchive-dev, ffmpeg -> ZIP BOT archive engine +
#                                                 Phase-2 /unzip extractor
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
ENV PYTHONPATH="/app:/app/ROXYBASICNEEDBOT"

CMD ["/bin/bash", "start.sh"]

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:ff6ea9,50:ff9462,100:ffa94f&height=120&section=header&text=Docker%20Deployment&fontSize=26&fontColor=ffffff&animation=fadeIn" width="100%" alt="Docker%20Deployment header" />

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

</div>


# 🐳 Docker Deployment Guide — PDF & Zip Maker Toolkit Bot

Adapted from the original ZIP BOT `DOCKER.md`, extended with the heavier system dependencies the
merged Dockerfile now installs for PDF tooling and `/unzip`.

## Prerequisites

- Docker ([Get Docker](https://docs.docker.com/get-docker/))
- Docker Compose (bundled with Docker Desktop)

## 1️⃣ Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your credentials (see [README.md → Configuration](README.md#configuration) for
every variable).

## 2️⃣ Build and run with Docker Compose (recommended)

```bash
docker-compose up -d       # build and start
docker-compose logs -f     # view logs
docker-compose down        # stop
```

## 3️⃣ Or build and run with plain Docker

```bash
docker build -t pdf-zip-maker-toolkit-bot .

docker run -d \
  --name pdf-zip-maker-toolkit-bot \
  --env-file .env \
  -p 8080:8080 \
  -v $(pwd)/work:/app/work \
  -v $(pwd)/downloads:/app/downloads \
  -v $(pwd)/archives:/app/archives \
  pdf-zip-maker-toolkit-bot

docker logs -f pdf-zip-maker-toolkit-bot
docker stop pdf-zip-maker-toolkit-bot && docker rm pdf-zip-maker-toolkit-bot
```

## What the Dockerfile installs

The merged `Dockerfile` installs the system packages **both** source bots needed, so every feature
works out of the box:

| Package | Needed for |
|---|---|
| `ghostscript` | PDF compression |
| `tesseract-ocr` + `tesseract-ocr-eng` | OCR |
| `libreoffice-nogui` | Office-format conversion |
| `wkhtmltopdf`, `ocrmypdf` | Web-to-PDF, OCR pipeline |
| `libmagic1` | File-type detection |
| `p7zip-full`, `unrar`, `libarchive-dev`, `libarchive13` | Archive creation + `/unzip` extraction |
| `ffmpeg` | `/unzip` video thumbnails/durations |

> **Note:** `unrar` is in Debian's *non-free* repo, so the Dockerfile enables `contrib non-free` in the
> apt sources (first `RUN` step) before installing packages. Without it the build fails with
> `Package 'unrar' has no installation candidate`.

## 🚀 Deploy to cloud

### Railway

```bash
npm install -g @railway/cli
railway login
railway init
railway up
```
Then add your environment variables in the Railway dashboard.

### Render

1. New Web Service → connect your GitHub repo → select Docker as the environment.
2. Add environment variables from your `.env`.
3. Deploy.

### DigitalOcean

```bash
git clone https://github.com/YOUR_GITHUB_USER/YOUR_REPO.git
cd PDF-Zip-Maker-Toolkit-Bot
cp .env.example .env   # edit with your credentials
docker-compose up -d
```

## 📊 Monitoring

```bash
docker ps                               # container status
docker-compose logs -f                  # logs
curl http://localhost:8080/health       # health check
curl http://localhost:8080/ping         # keep-alive ping
docker-compose restart                  # restart
```

## 🔧 Troubleshooting

- **Container keeps restarting** → `docker-compose logs`, verify `.env`, verify `MONGODB_URI`.
- **Can't connect to the bot** → verify `BOT_TOKEN`, check port 8080 is reachable, check firewall rules.
- **Out of disk space** → `docker system prune -a`; clean the `work/`, `downloads/`, `archives/` volumes.
- **`/unzip` "tool missing" message** → that archive family's optional system binary isn't installed;
  the Docker image already has all of them, so this should only happen on a manual/non-Docker install.

## 🛑 Stop and remove

```bash
docker-compose down       # stop
docker-compose down -v    # stop + remove volumes (deletes downloaded/extracted files)
docker rmi pdf-zip-maker-toolkit-bot
```

<div align="center">

<img src="assets/divider.svg" width="100%" height="6" alt="divider" />

[⬆️ Back to top](#) · [📖 Full README](README.md)

<sub>PDF & Zip Maker Toolkit Bot — original credit: RoxyBasicNeedBot · Licensed GPL v3</sub>

</div>

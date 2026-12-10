# ┌─────────────────────────────────────────────────────────────┐
# │           PDF & Zip Maker Toolkit Bot  (PdfZipToolkitBot)   │
# │   Unified keep-alive Flask server (rule C9)                   │
# ├─────────────────────────────────────────────────────────────┤
# │  Merge of: PDF BOT pulse/webkeeper.py (WebKeeper: "/","/ping", │
# │            "/webhook/bridge/<token>") + ZIP BOT                │
# │            modules/roxybot_keepalive.py (Flask "/","/health")  │
# │  Routes exposed: "/", "/health", "/ping", "/webhook/bridge/*"  │
# ├─────────────────────────────────────────────────────────────┤
# │  Original credit: RoxyBasicNeedBot                           │
# └─────────────────────────────────────────────────────────────┘

from flask import Flask, jsonify, request
import os
import threading
from tracer import logger
from core.nexus import settings

BOT_VERSION = "2.0.0"


class WebKeeper:
    def __init__(self):
        self.app = Flask("PdfZipToolkitBotWebKeeper")
        self._setup_routes()

    def _setup_routes(self):
        @self.app.route('/')
        def home():
            # Merged landing page: JSON for monitors, pretty HTML for browsers (ZIP BOT UX)
            if "text/html" in (request.headers.get("Accept") or ""):
                return f"""
                <html>
                    <head>
                        <title>PDF & Zip Maker Toolkit Bot</title>
                        <style>
                            body {{ font-family: Arial, sans-serif; background: linear-gradient(135deg, #0ea5e9 0%, #8b5cf6 50%, #ec4899 100%);
                                    color: white; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }}
                            .container {{ text-align: center; padding: 40px; background: rgba(255,255,255,0.1); border-radius: 20px; backdrop-filter: blur(10px); }}
                            h1 {{ margin: 0; font-size: 2.4em; }}
                            p {{ font-size: 1.1em; }}
                            a {{ color: #fff; text-decoration: none; font-weight: bold; }}
                        </style>
                    </head>
                    <body>
                        <div class="container">
                            <h1>📦📄 PDF & Zip Maker Toolkit Bot</h1>
                            <p>✅ Bot is running successfully!</p>
                            <p>Version: {BOT_VERSION}</p>
                            <hr>
                            {f'<p><a href="{settings.OWNED_CHANNEL}" target="_blank">📱 Telegram</a></p>' if settings.OWNED_CHANNEL else ''}
                        </div>
                    </body>
                </html>
                """
            return jsonify({
                "status": "alive",
                "service": "PDF & Zip Maker Toolkit Bot",
                "version": BOT_VERSION,
                "uptime_monitor": "enabled",
            })

        @self.app.route('/health')
        def health():
            return jsonify({"status": "healthy", "bot": "PdfZipToolkitBot", "version": BOT_VERSION})

        @self.app.route('/ping')
        def ping():
            return 'pong', 200

        @self.app.route('/webhook/bridge/<token>', methods=['POST'])
        def webhook_bridge(token):
            from core.nexus import bot
            expected_token = os.environ.get("BRIDGE_TOKEN") or bot.API_TOKEN
            if token != expected_token:
                return jsonify({"error": "Unauthorized"}), 403
            try:
                data = request.get_json(force=True)
                logger.info(f"Received bridge webhook event: {data.get('type')}")
                return jsonify({"status": "received"}), 200
            except Exception as e:
                logger.error(f"Error handling bridge webhook: {e}")
                return jsonify({"error": str(e)}), 500

    def start_async(self):
        def run():
            port = int(os.environ.get("PORT", 8080))
            host = os.environ.get("HOST", "0.0.0.0")
            logger.info(f"Starting unified keep-alive server on {host}:{port} (routes: /, /health, /ping)")
            self.app.run(host=host, port=port, debug=False, use_reloader=False)

        threading.Thread(target=run, daemon=True).start()


app = WebKeeper().app

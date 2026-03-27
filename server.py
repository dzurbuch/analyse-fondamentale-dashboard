#!/usr/bin/env python3
"""Micro-serveur pour le dashboard Analyses Fondamentales.
Sert les fichiers statiques et expose GET /api/analyses (liste des .md)."""

import http.server
import json
import os

PORT = int(os.environ.get("PORT", 8420))
BASE = os.path.dirname(os.path.abspath(__file__))
ANALYSES_DIR = os.path.join(BASE, "analyses")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE, **kwargs)

    def do_GET(self):
        if self.path == "/api/analyses":
            files = sorted(
                f for f in os.listdir(ANALYSES_DIR)
                if f.endswith("AnalyseFondamentale.md")
            ) if os.path.isdir(ANALYSES_DIR) else []
            payload = json.dumps({"analyses": [{"file": f} for f in files]})
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(payload.encode())
        else:
            super().do_GET()

    def log_message(self, format, *args):
        pass  # silence logs


if __name__ == "__main__":
    print(f"Dashboard → http://localhost:{PORT}")
    http.server.HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()

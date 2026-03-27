#!/usr/bin/env python3
"""Micro-serveur pour le dashboard Analyses Fondamentales.
Sert les fichiers statiques, liste les analyses, et proxy les cours Yahoo Finance."""

import http.server
import json
import os
import time
import urllib.request
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", 8420))
BASE = os.path.dirname(os.path.abspath(__file__))
ANALYSES_DIR = os.environ.get(
    "ANALYSES_DIR",
    os.path.expanduser("~/Documents/Claude/Projects/Analyses fondamentales"),
)

_quote_cache = {}
QUOTE_CACHE_TTL = 300  # 5 minutes


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE, **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/api/analyses":
            files = sorted(
                f for f in os.listdir(ANALYSES_DIR)
                if f.endswith("AnalyseFondamentale.md")
            ) if os.path.isdir(ANALYSES_DIR) else []
            self._json_response({"analyses": [{"file": f} for f in files]})

        elif parsed.path == "/api/quote":
            self._handle_quote(parse_qs(parsed.query))

        else:
            super().do_GET()

    def _json_response(self, data, status=200):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(payload)

    def _handle_quote(self, params):
        symbol = params.get("symbol", [""])[0]
        if not symbol:
            self._json_response({"error": "symbol required"}, 400)
            return

        now = time.time()
        if symbol in _quote_cache and now - _quote_cache[symbol]["ts"] < QUOTE_CACHE_TTL:
            self._json_response(_quote_cache[symbol]["data"])
            return

        try:
            url = (
                f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
                f"?range=1d&interval=1d"
            )
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            resp = urllib.request.urlopen(req, timeout=8)
            raw = json.loads(resp.read())

            meta = raw["chart"]["result"][0]["meta"]
            price = meta["regularMarketPrice"]
            prev = meta.get("chartPreviousClose", meta.get("previousClose", 0))
            quote = {
                "price": price,
                "previousClose": prev,
                "currency": meta.get("currency", ""),
                "change": round(price - prev, 2) if prev else 0,
                "changePercent": round(((price - prev) / prev) * 100, 2) if prev else 0,
            }
            _quote_cache[symbol] = {"ts": now, "data": quote}
            self._json_response(quote)

        except Exception as e:
            self._json_response({"error": str(e)}, 502)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print(f"Dashboard → http://localhost:{PORT}")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    server.serve_forever()

"""Campus: ask the student handbook a question in plain words.

Standard library server.
  GET  /                 the page
  GET  /static/<file>    css, js, the Arabic font
  GET  /api/meta         measured numbers and every entry title
  POST /api/ask          a question in, the best entries out
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from retrieve import Handbook

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
PORT = 8096

HB = Handbook()
AR = json.loads((ROOT / "corpus_ar.json").read_text(encoding="utf-8"))
RESULTS = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))


class Campus(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def send(self, body, status=200, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            return self.send((STATIC / "index.html").read_text(encoding="utf-8"),
                             ctype="text/html; charset=utf-8")
        if url.path.startswith("/static/"):
            name = url.path.split("/")[-1]
            target = STATIC / name
            if not target.exists():
                target = ROOT / "fonts" / name
            if not target.exists():
                return self.send({"error": "not found"}, 404)
            if target.suffix == ".ttf":
                return self.send(target.read_bytes(), ctype="font/ttf")
            kind = {"css": "text/css; charset=utf-8",
                    "js": "application/javascript; charset=utf-8"}.get(
                name.rsplit(".", 1)[-1], "text/plain; charset=utf-8")
            return self.send(target.read_text(encoding="utf-8"), ctype=kind)
        if url.path == "/api/meta":
            return self.send({"results": RESULTS,
                              "titles": [{"id": e["id"], "title": e["title"],
                                          "title_ar": AR.get(e["id"], ("", ""))[0]} for e in HB.entries]})
        return self.send({"error": "not found"}, 404)

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/api/ask":
            return self.send({"error": "not found"}, 404)
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self.send({"error": "bad json"}, 400)
        question = (payload.get("q") or "").strip()
        if not question:
            return self.send({"error": "empty question"}, 400)
        hits = HB.search(question, k=4)
        for h in hits:
            title_ar, text_ar = AR.get(h["id"], ("", ""))
            h["title_ar"], h["text_ar"] = title_ar, text_ar
        return self.send({"q": question, "hits": hits, "found": bool(hits)})


def main():
    print(f"Campus on http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Campus).serve_forever()


if __name__ == "__main__":
    main()

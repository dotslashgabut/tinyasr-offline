#!/usr/bin/env python3
"""Offline TinyASR server: python serve.py [--models PATH] [--port 8000]"""
import argparse, functools, http.server, json, pathlib, webbrowser

ROOT = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--models", default=str(ROOT / "models"))
ap.add_argument("--port", type=int, default=8000)
args = ap.parse_args()
MODELS = pathlib.Path(args.models).resolve()

class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                      ".wasm": "application/wasm", ".gz": "application/gzip", ".html": "text/html; charset=utf-8"}
    def translate_path(self, path):
        p = super().translate_path(path)
        rel = pathlib.Path(p).relative_to(ROOT)
        if rel.parts[:1] == ("models",):
            return str(MODELS.joinpath(*rel.parts[1:]))
        return p
    def do_GET(self):
        if self.path == "/api/models":
            body = json.dumps(sorted({f.name.removesuffix(".gz") for f in MODELS.glob("*")})).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            return self.wfile.write(body)
        if self.path.startswith("/blob/"):  # no .gz in the URL, so download managers leave it alone
            name = pathlib.Path(self.path[6:]).name
            f = next((f for f in (MODELS / (name + ".gz"), MODELS / name) if f.is_file()), None)
            if not f:
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(f.stat().st_size))
            self.end_headers()
            with f.open("rb") as src:
                return self.copyfile(src, self.wfile)
        super().do_GET()
    def end_headers(self):  # needed for multi-threaded WebAssembly
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Embedder-Policy", "require-corp")
        self.send_header("Cache-Control", "no-cache")  # always load the newest index.html
        super().end_headers()

url = f"http://127.0.0.1:{args.port}/"
print(f"TinyASR at {url}\nModels: {MODELS}")
server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), functools.partial(Handler, directory=str(ROOT)))
webbrowser.open(url)
server.serve_forever()

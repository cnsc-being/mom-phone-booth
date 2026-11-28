#!/usr/bin/env python3
"""Meditation Photo Booth - tiny local server (no extra packages needed).
Serves the booth page, streams the Miracle of Mind video (with seeking), and saves photos."""
import os, re, sys, json, datetime, subprocess, threading, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEO_NAME = "English - Miracle of Mind Experience 720p.mp4"


def find_video():
    """Look next to this script first, then one folder up (works for Mac and Windows)."""
    for c in (os.environ.get("PB_VIDEO"), os.path.join(HERE, VIDEO_NAME), os.path.join(os.path.dirname(HERE), VIDEO_NAME)):
        if c and os.path.exists(c):
            return c
    return os.path.join(HERE, VIDEO_NAME)


VIDEO_PATH = find_video()
PHOTOS = os.environ.get("PB_PHOTOS") or os.path.join(HERE, "photos")
PORT = int(os.environ.get("PB_PORT", "8765"))


def open_browser(url):
    """Open the booth in Chrome (or Edge on Windows); fall back to the default browser."""
    if os.environ.get("PB_NOOPEN"):
        return
    try:
        if sys.platform == "darwin":
            if subprocess.call(["open", "-a", "Google Chrome", url], stderr=subprocess.DEVNULL) == 0:
                return
        elif sys.platform.startswith("win"):
            roots = [os.environ.get(k) for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
            for rel in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
                for r in roots:
                    exe = os.path.join(r, rel) if r else None
                    if exe and os.path.exists(exe):
                        subprocess.Popen([exe, url])
                        return
    except Exception:
        pass
    webbrowser.open(url)


class Handler(BaseHTTPRequestHandler):
    server_version = "PhotoBooth/1.0"

    def log_message(self, fmt, *args):
        if "/video" not in (args[0] if args else ""):
            print("  ", fmt % args)

    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        try:
            if path in ("/", "/index.html"):
                with open(os.path.join(HERE, "index.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            if path == "/video":
                return self._video()
            if path == "/logo.png":
                # Logo printed on the Polaroid (red rounded logo on the white frame). To use another logo,
                # put the file in the assets folder and change the file name here.
                logo = os.path.join(HERE, "assets", "MiracleofMind_App_Logo.png")
                if not os.path.exists(logo):
                    return self._send(404, b"Logo not found")
                with open(logo, "rb") as f:
                    return self._send(200, f.read(), "image/png")
            return self._send(404, b"Not found")
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _video(self):
        if not os.path.exists(VIDEO_PATH):
            return self._send(404, ("Video not found: " + VIDEO_PATH).encode())
        size = os.path.getsize(VIDEO_PATH)
        start, end, status = 0, size - 1, 200
        m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)):
            status = 206
            if m.group(1):
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
            else:
                start = max(0, size - int(m.group(2)))
        if start > end or start >= size:
            self.send_response(416)
            self.send_header("Content-Range", "bytes */%d" % size)
            self.send_header("Content-Length", "0")
            return self.end_headers()
        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        self.end_headers()
        with open(VIDEO_PATH, "rb") as f:
            f.seek(start)
            left = length
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != "/save":
            return self._send(404, b"Not found")
        q = parse_qs(u.query)
        kind = "raw" if q.get("kind", ["polaroid"])[0] == "raw" else "polaroid"
        name = re.sub(r"[^A-Za-z0-9_-]+", "_", q.get("name", ["guest"])[0]).strip("_")[:40] or "guest"
        stamp = q.get("stamp", [datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")])[0]
        stamp = re.sub(r"[^0-9_-]", "", stamp)[:20] or datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        data = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        os.makedirs(PHOTOS, exist_ok=True)
        fname = "%s_%s_%s.%s" % (stamp, name, kind, "jpg" if kind == "raw" else "png")
        with open(os.path.join(PHOTOS, fname), "wb") as f:
            f.write(data)
        print("   saved", fname)
        self._send(200, json.dumps({"file": fname}).encode(), "application/json")


if __name__ == "__main__":
    print("Video  :", VIDEO_PATH, "" if os.path.exists(VIDEO_PATH) else "  <-- NOT FOUND")
    print("Photos :", PHOTOS)
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("Port %d is already in use - the booth server is probably already running." % PORT)
        open_browser("http://localhost:%d/" % PORT)
        raise SystemExit(0)
    print("Photo booth running at http://localhost:%d/  (Ctrl+C to stop)" % PORT)
    threading.Timer(1.0, open_browser, ["http://localhost:%d/" % PORT]).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

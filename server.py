"""Run with python3 server.py. No external dependencies."""
import subprocess
import io
import math
import secrets
import sqlite3
import struct
import wave
import re
from http.cookies import SimpleCookie
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).parent
PACKS = {
    'Hindi pop': ['Amber Sky', 'Evening Train', 'Paper Kites'],
    'English pop': ['Neon Radio', 'Summer Signal', 'Blue Avenue'],
    'Indie': ['Bedroom Moon', 'Quiet Parade', 'Window Seat'],
}
NOTES = [[0,4,7,9,7,4], [7,5,2,0,2,5], [2,5,9,7,5,2],
         [0,7,4,11,9,7], [4,4,2,7,9,5], [9,7,2,4,0,2],
         [0,3,5,10,7,5], [7,3,0,5,2,3], [2,9,5,3,7,0]]


def challenge(pack, day):
    songs = PACKS[pack]
    offset = hashlib.sha256(pack.encode()).digest()[0]
    title = songs[(day.toordinal() + offset) % len(songs)]
    titles = sum(PACKS.values(), [])
    return title, {'day': day.isoformat(), 'titles': sorted(titles),
                   'notes': NOTES[titles.index(title)], 'pack': pack}


LENGTHS = [0.1, 0.5, 1, 2, 5]
DB = os.getenv("SONGGUESSER_DB", str(ROOT / "rounds.sqlite3"))


def clip(notes, seconds):
    rate = 16000
    frames = bytearray()
    for i in range(int(rate * seconds)):
        beat, offset = divmod(i, rate // 4)
        freq = 261.63 * 2 ** (notes[beat % len(notes)] / 12)
        envelope = min(1, offset / 80, (rate // 4 - offset) / 160,
                       (rate * seconds - i) / 80)
        frames.extend(struct.pack("<h", int(9000 * envelope * math.sin(2 * math.pi * freq * offset / rate))))
    output = io.BytesIO()
    with wave.open(output, "wb") as audio:
        audio.setparams((1, 2, rate, 0, "NONE", ""))
        audio.writeframes(frames)
    return output.getvalue()


def recordings():
    folder = ROOT / "recordings"
    formats = {".mp3", ".m4a", ".wav", ".flac", ".ogg", ".aac", ".mp4"}
    return {p.stem: p for p in sorted(folder.glob("*"))
            if p.suffix.lower() in formats and not p.is_symlink() and p.is_file()}


def recording_preview(path):
    return subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file,pipe",
         "-i", str(path), "-t", "5", "-vn", "-ac", "1", "-ar", "22050",
         "-f", "wav", "pipe:1"], capture_output=True, check=True, timeout=10
    ).stdout


class Handler(BaseHTTPRequestHandler):
    def reply(self, data, mime, cookie=None):
        self.send_response(200)
        if cookie:
            self.send_header("Set-Cookie", f"player={cookie}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000")
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        self.handle_round()

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/recordings":
            return self.reply(json.dumps(sorted(recordings())).encode(), "application/json")
        if url.path == "/recording-preview":
            title = parse_qs(url.query).get("title", [""])[0]
            path = recordings().get(title)
            if path is None:
                return self.send_error(404)
            try:
                preview = recording_preview(path)
            except (OSError, subprocess.SubprocessError):
                return self.send_error(503, "Recording unavailable")
            return self.reply(preview, "audio/wav")
        if self.path == "/":
            return self.reply((ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        self.handle_round()

    def handle_round(self):
        url = urlparse(self.path)
        if (self.command, url.path) not in {("GET", "/daily"), ("GET", "/clip"), ("POST", "/guess")}:
            return self.send_error(404)
        q = dict(parse_qs(url.query, keep_blank_values=True))
        def field(name):
            return q.get(name, [""])[0]
        pack = field("pack")
        if pack not in PACKS:
            return self.send_error(400)
        today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
        answer, puzzle = challenge(pack, today)
        notes = puzzle.pop("notes")
        if url.path != "/daily" and field("day") != puzzle["day"]:
            return self.send_error(409)
        cookies = SimpleCookie(self.headers.get("Cookie", ""))
        token = cookies["player"].value if "player" in cookies else ""
        new = not re.fullmatch("[0-9a-f]{48}", token)
        if new:
            token = secrets.token_hex(24)
        key = (token, puzzle["day"], pack)
        with sqlite3.connect(DB) as db:
            db.execute("CREATE TABLE IF NOT EXISTS rounds(player TEXT, day TEXT, pack TEXT, history TEXT, PRIMARY KEY(player, day, pack))")
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT history FROM rounds WHERE player=? AND day=? AND pack=?", key).fetchone()
            history = json.loads(row[0]) if row else []
            if url.path == "/guess":
                title = field("title")
                if "title" not in q or (title and title not in puzzle["titles"]):
                    return self.send_error(400)
                if field("turn") != str(len(history)) or answer in history or len(history) == 5:
                    return self.send_error(409)
                history.append(title)
                db.execute("INSERT OR REPLACE INTO rounds VALUES(?,?,?,?)", (*key, json.dumps(history)))
        index = min(len(history), 4)
        won = answer in history
        done = won or len(history) == 5
        if url.path == "/clip":
            if done:
                return self.send_error(409)
            return self.reply(clip(notes, LENGTHS[index]), "audio/wav")
        puzzle.update(history=history, seconds=LENGTHS[index], win=won, answer=answer if done else None)
        self.reply(json.dumps(puzzle).encode(), "application/json", token if new else None)


if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', int(os.getenv('PORT', '8000'))), Handler).serve_forever()

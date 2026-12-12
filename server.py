"""Run with python3 server.py. No external dependencies."""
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


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == '/':
            data = (ROOT / 'index.html').read_bytes()
            mime = 'text/html; charset=utf-8'
        elif url.path in ('/daily', '/guess'):
            query = parse_qs(url.query)
            pack = query.get('pack', [''])[0]
            if pack not in PACKS:
                return self.send_error(400)
            today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
            title, result = challenge(pack, today)
            if url.path == '/guess':
                if query.get('day') != [today.isoformat()]:
                    return self.send_error(409)
                result = {'correct': query.get('title') == [title]}
                if query.get('end') == ['1'] or result['correct']:
                    result['answer'] = title
            data = json.dumps(result).encode()
            mime = 'application/json'
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', int(os.getenv('PORT', '8000'))), Handler).serve_forever()

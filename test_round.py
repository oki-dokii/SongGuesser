import io
import json
import tempfile
import threading
import unittest
import wave
from http.cookiejar import CookieJar
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPCookieProcessor, Request
from urllib.parse import urlencode
from unittest.mock import patch

import server


class DailyRoundTest(unittest.TestCase):
    def test_round(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(server, "DB", str(Path(tmp) / "round.db")), server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as http:
            threading.Thread(target=http.serve_forever, daemon=True).start()
            self.addCleanup(http.shutdown)
            client = build_opener(HTTPCookieProcessor(CookieJar()))
            query = {"pack": "Indie"}

            def call(path, method="GET", **fields):
                url = f"http://127.0.0.1:{http.server_port}/{path}?" + urlencode({**query, **fields})
                with client.open(Request(url, method=method)) as response:
                    return response.read()

            puzzle = json.loads(call("daily"))
            query["day"] = puzzle["day"]
            for turn, seconds in enumerate(server.LENGTHS):
                for replay in range(2):
                    with wave.open(io.BytesIO(call("clip"))) as wav:
                        self.assertEqual(wav.getnframes() / wav.getframerate(), seconds)
                result = json.loads(call("guess", "POST", turn=turn, title=""))
                self.assertEqual(json.loads(call("daily")), result)
                self.assertEqual(bool(result["answer"]), turn == 4)
                with self.assertRaises(HTTPError) as stale:
                    call("guess", "POST", turn=turn, title="")
                self.assertEqual(stale.exception.code, 409)
            client = build_opener(HTTPCookieProcessor(CookieJar()))
            self.assertEqual(json.loads(call("daily"))["history"], [])
            self.assertTrue(json.loads(call("guess", "POST", turn=0, title=result["answer"]))["win"])

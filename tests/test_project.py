import unittest
from unittest.mock import patch
from pathlib import Path
from threading import Thread
from urllib.request import urlopen
from server import Cow, ThreadingHTTPServer
from scripts.health import check
from scripts.analyze import report


class Tests(unittest.TestCase):
    def test_log(self):
        lines = Path(__file__).with_name("sample.log").read_text().splitlines()
        data = report(lines + ["bad"])
        self.assertEqual((data["requests"], data["errors_404"], data["skipped"]), (3, 1, 1))
        self.assertEqual(data["pages"][0], ("/", 2))
        self.assertEqual(data["clients"][0], ("192.0.2.1", 2))

    def test_http(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Cow) as server:
            Thread(target=server.serve_forever, daemon=True).start()
            base = f"http://127.0.0.1:{server.server_port}"
            try:
                self.assertTrue(check(base + "/healthz")[0])
                self.assertFalse(check(base + "/missing")[0])
                with patch("server.subprocess.check_output", return_value=b"<moo>"):
                    with urlopen(base) as res:
                        self.assertIn(b"&lt;moo&gt;", res.read())
                with patch("server.subprocess.check_output", side_effect=OSError):
                    self.assertFalse(check(base)[0])
            finally:
                server.shutdown()
        self.assertFalse(check(base, 1)[0])

import importlib.util
import json
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sami_server", ROOT / "run-local-chat.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = module.ThreadingHTTPServer(
            ("127.0.0.1", 0),
            lambda *args, **kwargs: module.IsolatedHandler(
                *args, directory=str(ROOT), **kwargs
            ),
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def test_frontend_and_isolation(self):
        with urlopen(self.base + "/local-chat.html", timeout=5) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.headers["Cross-Origin-Opener-Policy"], "same-origin")
            self.assertEqual(response.headers["Cross-Origin-Embedder-Policy"], "credentialless")
            html = response.read().decode("utf-8")
            for route in ("/browser-search", "/youtube-search", "/youtube-info", "/youtube-thumb"):
                self.assertIn(route, html)

    def test_images(self):
        for path in ("/chat-logo.png", "/chat-background.png"):
            with urlopen(self.base + path, timeout=5) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.read(8), b"\x89PNG\r\n\x1a\n")

    def test_invalid_requests(self):
        for path in ("/browser-search", "/youtube-search"):
            for payload in ([], None, "invalid", {}, 123):
                with self.subTest(path=path, payload=payload):
                    request = Request(self.base + path, data=json.dumps(payload).encode(),
                                      headers={"Content-Type": "application/json"})
                    with self.assertRaises(HTTPError) as raised:
                        urlopen(request, timeout=5)
                    with raised.exception as response:
                        self.assertEqual(response.code, 400)
                        self.assertIn("error", json.load(response))

    def test_invalid_video_ids(self):
        for route in ("/youtube-info", "/youtube-thumb"):
            with self.assertRaises(HTTPError) as raised:
                urlopen(self.base + route + "?id=invalid", timeout=5)
            with raised.exception as response:
                self.assertEqual(response.code, 400)

    def test_launcher(self):
        launcher = (ROOT / "START CHATBOT.bat").read_bytes()
        self.assertTrue(launcher.startswith(b"@echo off"))
        self.assertIn(b"run-local-chat.py", launcher)


if __name__ == "__main__":
    unittest.main()

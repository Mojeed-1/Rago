import json
import os
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from ansar_6.app import LabRequestHandler, main


class LocalApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), LabRequestHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join(timeout=2)
        cls.server.server_close()

    def post_json(self, path, payload):
        request = Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        return urlopen(request, timeout=2)

    def test_health_and_lab_data_are_available_locally(self):
        with urlopen(f"{self.base_url}/api/health", timeout=2) as response:
            health = json.load(response)
            self.assertEqual(response.headers.get("X-Content-Type-Options"), "nosniff")
            self.assertEqual(response.headers.get("X-Frame-Options"), "DENY")
            self.assertIn("default-src 'self'", response.headers.get("Content-Security-Policy", ""))
        with urlopen(f"{self.base_url}/api/lab-data", timeout=2) as response:
            data = json.load(response)

        self.assertEqual(health, {"status": "ok", "mode": "offline"})
        self.assertEqual(len(data["cases"]), 4)
        self.assertGreaterEqual(len(data["documents"]), 3)

    def test_retrieval_and_sft_export_endpoints(self):
        with self.post_json(
            "/api/retrieve", {"query": "password reset link expires", "limit": 3}
        ) as response:
            retrieval = json.load(response)
        self.assertEqual(retrieval["documents"][0]["id"], "IT-RESET-01")

        with self.post_json(
            "/api/export-sft",
            {"examples": [{"instruction": "Reset password", "output": "Use the reset link."}]},
        ) as response:
            exported = response.read().decode("utf-8")
            self.assertEqual(response.headers.get_content_type(), "application/x-ndjson")
        self.assertEqual(
            json.loads(exported),
            {"instruction": "Reset password", "output": "Use the reset link."},
        )

    def test_invalid_api_payload_returns_a_clear_400(self):
        with self.assertRaises(HTTPError) as error:
            self.post_json("/api/retrieve", {"query": "  "})

        self.assertEqual(error.exception.code, 400)
        try:
            response_body = json.load(error.exception)
        finally:
            error.exception.close()
        self.assertIn("non-empty search query", response_body["error"])

    def test_server_uses_host_and_port_from_host_environment(self):
        with (
            patch.dict(os.environ, {"HOST": "0.0.0.0", "PORT": "5010"}),
            patch.object(sys, "argv", ["ansar-6"]),
            patch("ansar_6.app.ThreadingHTTPServer") as server_factory,
        ):
            server = server_factory.return_value
            server.serve_forever.side_effect = KeyboardInterrupt
            main()

        server_factory.assert_called_once_with(("0.0.0.0", 5010), LabRequestHandler)
        server.server_close.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()

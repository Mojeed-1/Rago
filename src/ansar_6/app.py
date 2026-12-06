"""HTTP server for the dependency-free local training app."""

from __future__ import annotations

import argparse
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from ansar_6.core import (
    build_prompt,
    estimate_lora_parameters,
    lab_data,
    retrieve_documents,
    serialize_sft_examples,
)


STATIC_ROOT = Path(str(files("ansar_6").joinpath("static")))
MAX_REQUEST_BYTES = 1_000_000


class LabRequestHandler(SimpleHTTPRequestHandler):
    """Serve the local UI and small JSON endpoints used by its labs."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(STATIC_ROOT), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self'; script-src 'self'; connect-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
        super().end_headers()

    def do_GET(self) -> None:
        route = urlsplit(self.path).path
        if route == "/api/health":
            self._send_json({"status": "ok", "mode": "offline"})
            return
        if route == "/api/lab-data":
            self._send_json(lab_data())
            return
        super().do_GET()

    def do_POST(self) -> None:
        route = urlsplit(self.path).path
        try:
            payload = self._read_json()
            if route == "/api/retrieve":
                query = payload.get("query")
                limit = payload.get("limit", 3)
                self._send_json({"documents": retrieve_documents(query, limit)})
                return
            if route == "/api/prompt":
                query = payload.get("query")
                evidence = payload.get("documents")
                if evidence is not None and not isinstance(evidence, list):
                    raise ValueError("'documents' must be a list.")
                self._send_json({"prompt": build_prompt(query, evidence)})
                return
            if route == "/api/estimate":
                result = estimate_lora_parameters(
                    rank=payload.get("rank"),
                    hidden_size=payload.get("hidden_size"),
                    num_layers=payload.get("num_layers"),
                    target_modules=payload.get("target_modules"),
                    base_parameters=payload.get("base_parameters", 1_000_000_000),
                )
                self._send_json(result)
                return
            if route == "/api/export-sft":
                examples = payload.get("examples")
                content = serialize_sft_examples(examples)
                body = content.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                self.send_header(
                    "Content-Disposition", 'attachment; filename="week6-sft-examples.jsonl"'
                )
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_error(404, "Not found")
        except ValueError as error:
            self._send_json({"error": str(error)}, status=400)

    def _read_json(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise ValueError("Invalid Content-Length header.") from error
        if length < 0 or length > MAX_REQUEST_BYTES:
            raise ValueError("Request body must be no larger than 1 MB.")
        raw_body = self.rfile.read(length)
        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError("Request body must be valid UTF-8 JSON.") from error
        if not isinstance(payload, dict):
            raise ValueError("Request body must be a JSON object.")
        return payload

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the ANSAR Week 6 offline adaptation lab.")
    parser.add_argument(
        "--host",
        default=os.environ.get("HOST", "127.0.0.1"),
        help="Bind address (default: 127.0.0.1; use 0.0.0.0 behind a hosting proxy).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=os.environ.get("PORT", "8765"),
        help="Port to listen on (default: 8765; hosting platforms set PORT).",
    )
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535.")
    if not args.host:
        parser.error("--host must not be empty.")

    server = ThreadingHTTPServer((args.host, args.port), LabRequestHandler)
    display_host = "127.0.0.1" if args.host == "0.0.0.0" else args.host
    print(f"ANSAR Week 6 Adaptation Lab: http://{display_host}:{args.port}")
    print("Offline mode: no model calls or external network requests.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping the local lab.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

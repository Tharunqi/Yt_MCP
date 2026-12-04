"""Serve a loopback-only browser interface that calls tools over MCP."""

import asyncio
import json
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

_ALLOWED_TOOLS = {
    "health_check",
    "find_similar_videos",
    "find_similar_channels",
    "recommend_videos",
    "analyze_engagement",
    "summarize_video_metadata",
    "analyze_video",
    "analyze_playlist",
    "preview_playlist",
    "create_playlist_from_preview",
}
_PAGE = Path(__file__).with_name("ui.html")


async def _call_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Open a short-lived MCP client session and invoke one registered tool."""
    server_url = os.getenv("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp")
    async with streamable_http_client(server_url) as streams:
        read_stream, write_stream = streams[:2]
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)

    structured = getattr(result, "structuredContent", None)
    if structured is None:
        structured = getattr(result, "structured_content", None)
    if structured is not None:
        payload: Any = structured
    else:
        texts = [
            item.text
            for item in getattr(result, "content", [])
            if getattr(item, "type", None) == "text"
        ]
        joined = "\n".join(texts)
        try:
            payload = json.loads(joined)
        except json.JSONDecodeError:
            payload = joined

    return {"is_error": bool(getattr(result, "isError", False)), "result": payload}


class _UIHandler(BaseHTTPRequestHandler):
    """Handle the static app page and same-origin tool calls."""

    server_version = "YouTubeMCPUI/1.0"

    def do_GET(self) -> None:
        if urlsplit(self.path).path == "/api/health":
            try:
                result = asyncio.run(_call_tool("health_check", {}))
            except Exception:
                self._send_json(
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    {"status": "offline", "message": "MCP server is not reachable."},
                )
                return
            self._send_json(
                HTTPStatus.OK if not result["is_error"] else HTTPStatus.SERVICE_UNAVAILABLE,
                {"status": "connected" if not result["is_error"] else "offline"},
            )
            return
        if urlsplit(self.path).path != "/":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        try:
            page = _PAGE.read_bytes()
        except OSError:
            self.send_error(HTTPStatus.INTERNAL_SERVER_ERROR, "UI page is unavailable")
            return
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.send_header("X-Content-Type-Options", "nosniff")
        content_security_policy = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; "
            "script-src 'self' 'unsafe-inline'; connect-src 'self'; "
            "frame-ancestors 'none'"
        )
        self.send_header("Content-Security-Policy", content_security_policy)
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self) -> None:
        if urlsplit(self.path).path != "/api/tool":
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        if not self._is_local_origin():
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Local browser requests only."})
            return
        if self.headers.get_content_type() != "application/json":
            self._send_json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Expected JSON."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 64_000:
                raise ValueError
            request = json.loads(self.rfile.read(length))
            tool_name = request["tool"]
            arguments = request.get("arguments", {})
            if tool_name not in _ALLOWED_TOOLS or not isinstance(arguments, dict):
                raise ValueError
        except (ValueError, KeyError, TypeError, json.JSONDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid tool request."})
            return

        try:
            response = asyncio.run(_call_tool(tool_name, arguments))
        except Exception:
            self._send_json(
                HTTPStatus.BAD_GATEWAY,
                {
                    "error": (
                        "The MCP server could not complete the request. "
                        "Check that the local stack is running."
                    )
                },
            )
            return
        self._send_json(HTTPStatus.BAD_GATEWAY if response["is_error"] else HTTPStatus.OK, response)

    def _is_local_origin(self) -> bool:
        """Reject cross-site posts; the UI is intended for a loopback browser."""
        origin = self.headers.get("Origin")
        if not origin:
            return True
        parsed = urlsplit(origin)
        request_host = self.headers.get("Host", "").casefold()
        return (
            parsed.scheme == "http"
            and parsed.hostname in {"localhost", "127.0.0.1", "::1"}
            and parsed.netloc.casefold() == request_host
        )

    def _send_json(self, status: HTTPStatus, value: dict[str, Any]) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string: str, *args: Any) -> None:
        """Log request paths only; request payloads may contain private inputs."""
        super().log_message(format_string, *args)


def main() -> None:
    """Run the local UI HTTP server."""
    host = os.getenv("UI_HOST", "127.0.0.1")
    port = int(os.getenv("UI_PORT", "8081"))
    server = ThreadingHTTPServer((host, port), _UIHandler)
    print(f"YouTube MCP UI listening on {host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()

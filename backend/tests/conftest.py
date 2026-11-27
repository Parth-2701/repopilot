import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from app import github_client
from app.config import settings


class FakeGemini:
    """A local HTTP server that stands in for Gemini, so the real SDK is exercised."""

    def __init__(self):
        self.requests, self.replies = [], []
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["content-length"])))
                fake.requests.append(body)
                reply = fake.replies.pop(0) if fake.replies else (500, {})
                code, data = reply(body) if callable(reply) else reply
                raw = json.dumps(data).encode()
                self.send_response(code)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"


def calls(*tools):
    """Model reply that requests tools. Each tool is a name or (name, args)."""
    steps = [{"type": "thought", "signature": "c2ln"}]
    for n, t in enumerate(tools):
        name, args = t if isinstance(t, tuple) else (t, {})
        steps.append({"type": "function_call", "id": f"call{n}", "name": name, "arguments": args})
    return 200, {"id": "int_x", "status": "requires_action", "steps": steps}


def text(value):
    return 200, {"id": "int_y", "status": "completed", "steps": [
        {"type": "model_output", "content": [{"type": "text", "text": value}]}]}


def raw_issue(n, title="App crashes on startup", body="It crashes when I run it.", **extra):
    return {"number": n, "title": title, "body": body, "state": "open",
            "html_url": f"https://github.com/o/r/issues/{n}",
            "created_at": "2026-01-01T00:00:00Z", "updated_at": "2026-01-02T00:00:00Z",
            "comments": 0, "labels": [{"name": "bug"}], "user": {"login": "a"}} | extra


@pytest.fixture
def gemini():
    fake = FakeGemini()
    yield fake
    fake.server.shutdown()


@pytest.fixture(autouse=True)
def isolate(tmp_path, monkeypatch):
    github_client._cache.clear()
    monkeypatch.setattr(settings, "database_path", str(tmp_path / "t.db"))
    monkeypatch.setattr(settings, "github_token", "")

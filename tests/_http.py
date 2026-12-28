"""Loopback servers for gateway, retry and readiness tests."""
import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


@contextmanager
def serving(server):
    thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": .02}, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        thread.join(3)
        server.server_close()


def completion(text="Translated", reason="stop", pt=42, ct=3):
    return {"choices": [{"text": text, "finish_reason": reason}],
            "usage": {"prompt_tokens": pt, "completion_tokens": ct}}


class FakeLlama(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append((self.path, body))
        value = self.server.responses.pop(0) if self.server.responses else completion()
        if callable(value):
            value = value()
        payload = json.dumps(value).encode("utf-8")
        self.send_response(value.get("status", 200))
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        try:
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # The timeout tests deliberately close the client before this write.
            pass

    def log_message(self, *_):
        pass


def llama_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
    server.requests, server.responses = [], []
    return server

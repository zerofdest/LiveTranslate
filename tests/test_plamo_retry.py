"""Exercise the managed retry protocol through both local HTTP hops."""

from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time

import httpx
import pytest

from livetranslate.config.defaults import PLAMO_PROFILE
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.translation.plamo import client, gateway
from livetranslate.translation.translator import Translator


@contextmanager
def _serving(server):
    with server:
        worker = threading.Thread(target=server.serve_forever, args=(.01,), daemon=True)
        worker.start()
        try:
            yield server
        finally:
            server.shutdown()
            worker.join(timeout=2)


@pytest.fixture
def local_pair():
    attempts, prompts = [], []

    class Llama(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            prompts.append(json.loads(self.rfile.read(int(self.headers["Content-Length"])))["prompt"])
            delay, text, pt, ct, status = attempts.pop(0)
            time.sleep(delay)
            record = {"usage": {"prompt_tokens": pt, "completion_tokens": ct}}
            if status == 200:
                record["choices"] = [{"text": text, "finish_reason": "stop"}]
            else:
                record["error"] = {"message": text}
            data = json.dumps(record).encode()
            self.send_response(status)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    settings = GatewaySettings.from_settings({"timeout": 1, "asr_language": "ja",
                                              "target_language": "en"}, PLAMO_PROFILE)
    with _serving(ThreadingHTTPServer(("127.0.0.1", 0), Llama)) as backend:
        service = gateway.PlamoService(backend.server_port, "test", settings=settings,
                                       console_writer=lambda _: None)
        with _serving(gateway.make_server(0, service)) as server:
            url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
            yield url, attempts, prompts


def test_retry_resets_client_timeout_and_preserves_usage(local_pair):
    url, attempts, prompts = local_pair
    # Both attempts finish within one second, their combined time exceeds it.
    attempts.extend([(.62, "  ", 7, 1, 200), (.62, "Recovered", 8, 2, 200)])
    result = client.request_live_translation(url, "原文", 1)
    assert result["choices"][0]["message"]["content"] == "Recovered"
    assert result["usage"] == {"prompt_tokens": 15, "completion_tokens": 3, "total_tokens": 18}
    assert len(prompts) == 2 and prompts[0] == prompts[1]


@pytest.mark.parametrize("retry", (False, True))
def test_slow_attempt_does_not_get_two_timeouts(local_pair, retry):
    url, attempts, prompts = local_pair
    if retry:
        attempts.append((0, "", 7, 1, 200))
    # A blanket multiplier would incorrectly let this slow attempt succeed.
    attempts.append((.45, "Late", 8, 2, 200))
    with pytest.raises(TimeoutError) as error:
        client.request_live_translation(url, "原文", .3)
    assert len(prompts) == (2 if retry else 1)
    if retry:
        assert error.value.usage == {"prompt_tokens": 7, "completion_tokens": 1}


def test_backend_retry_failure_reports_both_attempts(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([(0, "", 7, 1, 200), (0, "Retry failed", 8, 2, 500)])
    translator = Translator(url, "", "test", prompt_profile=PLAMO_PROFILE, timeout=1)
    with pytest.raises(RuntimeError, match="HTTP 502: HTTP 500: .*Retry failed") as error:
        translator.translate("原文", "ja")
    assert error.value.usage == {"prompt_tokens": 15, "completion_tokens": 3}
    assert translator.last_usage == (15, 3)


def test_unnegotiated_gateway_retry_still_returns_one_json_document(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([(0, "", 7, 1, 200), (0, "OK", 8, 2, 200)])
    with httpx.Client(trust_env=False, timeout=2) as http:
        response = http.post(url, headers={"X-LiveTranslate-Client": "LiveTranslate"},
                             json={"messages": [{"role": "user", "content": "原文"}]})
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    assert response.json()["usage"]["total_tokens"] == 18


def test_missing_counts_cannot_erase_the_other_attempt(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([(0, None, 7, None, 200), (0, "Recovered", -1, 2, 200)])
    response = client.request_live_translation(url, "原文", 1)
    assert response["usage"] == {"prompt_tokens": 7, "completion_tokens": 2, "total_tokens": 9}

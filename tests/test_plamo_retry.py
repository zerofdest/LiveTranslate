"""Exercise the managed retry protocol through both local HTTP hops."""

import time

import httpx
import pytest

from livetranslate.config.defaults import PLAMO_PROFILE
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.translation.plamo import client, gateway
from livetranslate.translation.translator import Translator

from ._http import completion, llama_server, serving


def attempt(delay, text, pt, ct, status=200):
    def reply():
        if delay:
            time.sleep(delay)
        result = completion(text, pt=pt, ct=ct)
        if status != 200:
            result = {"status": status, "error": {"message": text}, "usage": result["usage"]}
        return result
    return reply


@pytest.fixture
def local_pair():
    settings = GatewaySettings.from_settings({"timeout": 1, "asr_language": "ja",
                                              "target_language": "en"}, PLAMO_PROFILE)
    with serving(llama_server()) as backend:
        service = gateway.PlamoService(backend.server_port, "test", settings=settings,
                                       console_writer=lambda _: None)
        with serving(gateway.make_server(0, service)) as server:
            url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
            yield url, backend.responses, backend.requests


def test_retry_resets_client_timeout_and_preserves_usage(local_pair):
    url, attempts, requests = local_pair
    # Both attempts finish within one second, their combined time exceeds it.
    attempts.extend([attempt(.62, "  ", 7, 1), attempt(.62, "Recovered", 8, 2)])
    result = client.request_live_translation(url, "原文", 1)
    assert result["choices"][0]["message"]["content"] == "Recovered"
    assert result["usage"] == {"prompt_tokens": 15, "completion_tokens": 3, "total_tokens": 18}
    assert len(requests) == 2 and requests[0][1]["prompt"] == requests[1][1]["prompt"]


@pytest.mark.parametrize("retry", (False, True))
def test_slow_attempt_does_not_get_two_timeouts(local_pair, retry):
    url, attempts, requests = local_pair
    if retry:
        attempts.append(attempt(0, "", 7, 1))
    # A blanket multiplier would incorrectly let this slow attempt succeed.
    attempts.append(attempt(.45, "Late", 8, 2))
    with pytest.raises(TimeoutError) as error:
        client.request_live_translation(url, "原文", .3)
    assert len(requests) == (2 if retry else 1)
    if retry:
        assert error.value.usage == {"prompt_tokens": 7, "completion_tokens": 1}


def test_backend_retry_failure_reports_both_attempts(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([attempt(0, "", 7, 1), attempt(0, "Retry failed", 8, 2, 500)])
    translator = Translator(url, "", "test", prompt_profile=PLAMO_PROFILE, timeout=1)
    with pytest.raises(RuntimeError, match="HTTP 502: HTTP 500: .*Retry failed") as error:
        translator.translate("原文", "ja")
    assert error.value.usage == {"prompt_tokens": 15, "completion_tokens": 3}
    assert translator.last_usage == (15, 3)


def test_unnegotiated_gateway_retry_still_returns_one_json_document(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([attempt(0, "", 7, 1), attempt(0, "OK", 8, 2)])
    with httpx.Client(trust_env=False, timeout=2) as http:
        response = http.post(url, headers={"X-LiveTranslate-Client": "LiveTranslate"},
                             json={"messages": [{"role": "user", "content": "原文"}]})
    assert response.status_code == 200
    assert response.headers["Content-Type"].startswith("application/json")
    assert response.json()["usage"]["total_tokens"] == 18


def test_missing_counts_cannot_erase_the_other_attempt(local_pair):
    url, attempts, _ = local_pair
    attempts.extend([attempt(0, None, 7, None), attempt(0, "Recovered", -1, 2)])
    response = client.request_live_translation(url, "原文", 1)
    assert response["usage"] == {"prompt_tokens": 7, "completion_tokens": 2, "total_tokens": 9}

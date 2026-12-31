"""Controller to gateway to llama over real loopback HTTP, including late replies."""
from decimal import Decimal
from http.server import ThreadingHTTPServer
import json
import threading
import time
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.config.defaults import HYMT_PROFILE, PLAMO_PROFILE, STARTUP_CONFIG
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.pipeline import controller
from livetranslate.translation.hymt import gateway as hymt
from livetranslate.translation.plamo import gateway as plamo
from livetranslate.translation.translator import Translator
from ._http import FakeLlama, completion, serving


class SlowLlama(FakeLlama):
    """Wait for a real TCP disconnect before allowing the first handler to finish."""

    def do_POST(self):
        server = self.server
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        server.prompts.append(body["prompt"])
        index = len(server.prompts)
        server.starts.append(time.perf_counter())
        if index in server.slow:
            self.connection.settimeout(1.5)
            if server.partial:
                self.send_response(200)
                self.send_header("Content-Length", "10000")
                self.end_headers()
                self.wfile.write(b'{"choices":[')
            try:
                closed = self.connection.recv(1) == b""
            except ConnectionError:
                closed = True
            except TimeoutError:
                closed = False
            if closed:
                server.disconnects[index] = time.perf_counter()
                server.closed[index].set()
            server.release.wait(2)
            text = "discarded"
        else:
            text = "accepted"
        payload = json.dumps(completion(text)).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except ConnectionError:
            pass
        finally:
            server.done[index].set()


@pytest.fixture(params=[PLAMO_PROFILE, HYMT_PROFILE])
def pair(request, monkeypatch):
    profile = request.param
    module = plamo if profile == PLAMO_PROFILE else hymt
    make_server = plamo.make_server if module is plamo else hymt.make_hymt_server
    service_type = plamo.PlamoService if module is plamo else hymt.HymtService
    index = Mock()
    index.match.return_value = [{"source": "east", "target": "glossary-entry"}]
    monkeypatch.setattr(module, "get_glossary_index", lambda *_: index)
    settings = GatewaySettings.from_settings({
        "asr_language": "en", "target_language": "zh-hant", "timeout": 3,
        "translation_prompts": {profile: "custom-instruction"},
        "subtitle_mode": {"lines": [{"type": "translation", "lang": "ja", "enabled": True}]},
    }, profile)
    backend = ThreadingHTTPServer(("127.0.0.1", 0), SlowLlama)
    backend.prompts, backend.starts, backend.disconnects = [], [], {}
    backend.release = threading.Event()
    backend.closed = {i: threading.Event() for i in range(1, 6)}
    backend.done = {i: threading.Event() for i in range(1, 6)}
    backend.slow, backend.partial = {1}, False
    with serving(backend):
        service = service_type(backend.server_port, "local", settings=settings, console_writer=lambda _: None)
        service.history_store.record(1, "old source")
        with serving(make_server(0, service)) as gateway:
            url = f"http://127.0.0.1:{gateway.server_port}/v1/chat/completions"
            translator = Translator(url, "", "local", prompt_profile=profile, timeout=3)
            translator.record_source = Mock(side_effect=lambda text, msg_id: service.history_store.record(msg_id, text))
            monkeypatch.setattr(controller, "AudioCapture", Mock())
            display = Mock(caption_targets=frozenset())
            app = controller.LiveTranslateApp(STARTUP_CONFIG, display=display)
            app._install_translator(translator, "zh-hant")
            app._runtime_settings = {"max_translate_time_ms": 150}
            try:
                yield app, backend, service, profile
            finally:
                backend.release.set()
                translator.close()


@pytest.mark.parametrize("partial", [False, True])
def test_timeout_interrupts_backend_and_retries_only_current_source(pair, partial):
    app, backend, service, profile = pair
    backend.partial = partial
    started = time.perf_counter()
    app._translate_segment(2, "east bridge", "en")
    assert backend.closed[1].wait(.5), "The llama connection was left open"
    assert .10 <= backend.disconnects[1] - started < .8
    assert .10 <= backend.starts[1] - started < .8
    assert not backend.done[1].is_set(), "Retry waited for the old handler to return"
    original, retry = backend.prompts
    assert "old source" in original and "custom-instruction" in original
    assert "old source" not in retry
    assert "glossary-entry" in retry and "east bridge" in retry
    if profile == PLAMO_PROFILE:
        assert "<|plamo:tag|>context" in original
        assert "<|plamo:tag|>context" not in retry
        assert retry == original.replace("<|plamo:tag|>context<|plamo:msg|>custom-instruction\nold source", "")
    else:
        assert "[Background Information]" not in retry
        assert retry == original.replace("[Background Information]\nold source\n\n", "")
    backend.release.set()
    assert backend.done[1].wait(1)
    display = app._display
    display.update_translation.assert_called_once()
    segment, text, delay = display.update_translation.call_args.args
    assert segment == 2 and text == "accepted" and delay >= 150
    display.update_text.assert_called_once()
    assert "discarded" not in str(display.mock_calls)
    assert service.history_store.snapshot() == ("old source", "east bridge")
    assert app._translate_count == 1 and app._total_prompt_tokens == 42
    app._translate_segment(3, "next", "en")
    assert "old source\neast bridge" in backend.prompts[-1]


def test_second_timeout_stops_and_next_segment_runs(pair):
    app, backend, _, _ = pair
    backend.slow = {1, 2}
    app._translate_segment(2, "east", "en")
    assert len(backend.prompts) == 2
    assert all(backend.closed[i].wait(.5) for i in (1, 2))
    assert "Max Translate Time exceeded on retry" in app._display.update_translation.call_args.args[1]
    assert app._display.update_translation.call_args.args[2] >= 300
    app._translate_segment(3, "new", "en")
    assert app._display.update_translation.call_args.args[1] == "accepted"
    assert len(backend.prompts) == 3


def test_extra_subtitle_keeps_target_slot_and_does_not_duplicate_history(pair):
    app, backend, service, profile = pair
    backend.slow = {2}
    app._display.caption_targets = frozenset({"ja"})
    app._translate_segment(2, "east bridge", "en")
    assert backend.closed[2].wait(.5)
    primary, extra, retry = backend.prompts
    assert "old source" in primary and "old source" in extra and "old source" not in retry
    if profile == PLAMO_PROFILE:
        assert "<|plamo:val|>ja" in extra and "<|plamo:val|>ja" in retry
    assert service.history_store.snapshot() == ("old source", "east bridge")
    assert app._display.update_text.call_args.args[1]["ja"] == "accepted"
    assert app._total_prompt_tokens == 84


def test_disabled_original_transport_uses_history(pair):
    app, backend, _, _ = pair
    app._runtime_settings = {"max_translate_time_ms": None}
    backend.slow = set()
    app._translate_segment(2, "east", "en")
    assert len(backend.prompts) == 1 and "old source" in backend.prompts[0]
    assert app._display.update_translation.call_args.args[1] == "accepted"


def test_deadline_includes_processing_and_ignores_api(monkeypatch):
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    app = controller.LiveTranslateApp(STARTUP_CONFIG)
    app._runtime_settings = {"max_translate_time_ms": 100}
    client = Mock(last_usage=(2, 1), last_cost=Decimal(0), uses_local_gateway=True)
    client.translate.side_effect = ["late", "on time", "api"]
    ticks = [0, 100_000_001, 110_000_000, 210_000_000, 220_000_000, 500_000_000]
    monkeypatch.setattr(controller, "time", SimpleNamespace(perf_counter_ns=Mock(side_effect=ticks)))
    assert app._timed_request(client, "text", "en") == ("on time", 210)
    assert [c.kwargs["deadline_ns"] for c in client.translate.call_args_list] == [100_000_000, 210_000_000]
    client.uses_local_gateway = False
    assert app._timed_request(client, "text", "en") == ("api", 280)
    client.translate.assert_called_with("text", "en", remember=True)
    assert app._total_prompt_tokens == 6


def test_non_deadline_error_is_not_retried(monkeypatch):
    monkeypatch.setattr(controller, "AudioCapture", Mock())
    app = controller.LiveTranslateApp(STARTUP_CONFIG)
    app._runtime_settings = {"max_translate_time_ms": 500}
    client = Mock(last_usage=(0, 0), last_cost=Decimal(0), uses_local_gateway=True)
    client.translate.side_effect = RuntimeError("HTTP 502")
    with pytest.raises(RuntimeError, match="HTTP 502"):
        app._timed_request(client, "text", "en")
    client.translate.assert_called_once()

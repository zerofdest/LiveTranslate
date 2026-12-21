"""Real translator request paths, local gateway and backend context contracts."""
import json
import io
import socket
from dataclasses import replace
import threading
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import quote
from urllib.request import urlopen
from unittest.mock import Mock, patch

import pytest

from livetranslate.config.defaults import API_TIMEOUT, API_CONNECT_TIMEOUT, USER_DEFAULTS, PLAMO_PROFILE, HYMT_PROFILE
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.translation import glossary as glossary
from livetranslate.translation import translator as tm
from livetranslate.translation.hymt import prompt as hymt, gateway as hymt_gateway
from livetranslate.translation.hymt.diagnostics import ConsoleRelay
from livetranslate.translation import history
from livetranslate.translation.plamo import client, gateway, prompt as plamo


def response(text, pt=12, ct=4):
    return SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=text), text=text)],
        usage=SimpleNamespace(prompt_tokens=pt, completion_tokens=ct),
    )


def test_openai_translation_request_response_and_errors(monkeypatch):
    api = Mock()
    create = api.chat.completions.create
    monkeypatch.setattr(tm, "make_openai_client", lambda *a, **k: api)
    t = tm.Translator("https://api.deepseek.com/v1", "mock-key", "deepseek-v4-pro",
                      system_prompt="Translate {source_lang} into {target_lang}.",
                      target_language="zh-hant", json_response=True, thinking_style="auto",
                      extra_body={"stream": True, "stream_options": {"include_usage": True}, "seed": 123})
    t.set_context_turns(2)
    create.return_value = response('{"t":"譯文"}')
    assert t.translate("日本語", "ja") == "譯文"
    create.assert_called_once()
    args = create.call_args.kwargs
    assert args["messages"] == [
        {"role": "system", "content": 'Translate 日本語 into 繁體中文.\nRespond in JSON format: {"t": "translated text"}'},
        {"role": "user", "content": "日本語"},
    ]
    assert args["stream"] is False
    assert args["extra_body"] == {"thinking": {"type": "disabled"}, "seed": 123}
    assert args["response_format"]["type"] == "json_schema"
    assert t.last_usage == (12, 4)
    assert t.source_history_snapshot() == ("日本語",)
    create.side_effect = TimeoutError("test failure")
    with pytest.raises(TimeoutError):
        t.translate("failed", "ja")
    assert create.call_count == 2
    assert t.source_history_snapshot() == ("日本語",)


def test_api_timeout_defaults_and_hot_update(tmp_path, monkeypatch):
    # Use the actual SDK timeout configuration, without sending a request.
    with tm.make_openai_client("http://127.0.0.1:1234/v1", "") as api:
        assert api.timeout.connect == API_CONNECT_TIMEOUT
        assert api.timeout.read == api.timeout.write == api.timeout.pool == API_TIMEOUT

    t = tm.Translator("http://127.0.0.1:1234/v1", "", "model")
    try:
        assert t._timeout == USER_DEFAULTS["timeout"] == API_TIMEOUT == 5

        def assert_timeout(value):
            timeout = t._client.timeout
            assert timeout.connect == API_CONNECT_TIMEOUT
            assert timeout.read == timeout.write == timeout.pool == value
            assert t._timeout == value

        assert_timeout(5)
        for value in (20, 2, 5):
            t.set_timeout(value)
            assert_timeout(value)
    finally:
        t._client.close()

    # The gateway keeps its committed snapshot even if the file changes.
    settings = tmp_path / "settings.json"
    settings.write_text('{"timeout": 20}')
    service = gateway.PlamoService(1234, "model", settings=GatewaySettings.from_settings({}, PLAMO_PROFILE),
                                  history_store=history.SourceHistoryStore(),
                                  glossary_output=tmp_path / "glossary.json")
    request = Mock(return_value=completion())
    monkeypatch.setattr(gateway, "_request", request)
    service.translate("Original", "ja", "en")
    assert request.call_args.args[-1] == API_TIMEOUT
    updated = GatewaySettings.from_settings({"timeout": 20}, PLAMO_PROFILE, 1)
    service.update_settings(updated)
    settings.unlink()
    service.translate("Original", "ja", "en")
    assert request.call_args.args[-1] == 20


def test_openai_repetition_never_enters_source_history(monkeypatch):
    api = Mock()
    monkeypatch.setattr(tm, "make_openai_client", lambda *a, **k: api)
    t = tm.Translator("http://localhost/v1", "", "model", thinking_style="off")
    t.set_context_turns(3)
    api.chat.completions.create.return_value = response("1234567890" * 6)
    with pytest.raises(tm.RepetitionError):
        t.translate("original", "en")
    assert t.source_history_snapshot() == ()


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
        payload = json.dumps(value).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *_):
        pass


@pytest.fixture
def plamo_session(tmp_path):
    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    store = history.SourceHistoryStore()
    previous = {}
    config = None
    service = None
    revision = 0

    def configure(text="ぶいすぽ,VSPO!\n", *, force=False):
        nonlocal previous, config, revision
        source.write_text(text, encoding="utf-8")
        local = {"glossary_path": str(source), "context_turns": 2}
        error = glossary.prepare_glossary_settings(local, previous, index, force=force)
        revision += 1
        config = GatewaySettings.from_settings({"translation_prompts": {"plamo3": "Context {source_lang}"},
                             "llama_cpp_local": local, "timeout": 3}, PLAMO_PROFILE, revision)
        if service is not None:
            service.update_settings(config)
        previous = local
        return error

    assert configure() is None
    backend = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
    backend.requests, backend.responses = [], []
    service = gateway.PlamoService(backend.server_port, "test-model", settings=config,
                                  history_store=store, glossary_output=index)
    with serving(backend), serving(gateway.make_server(0, service)) as server:
        url = f"http://127.0.0.1:{server.server_port}/translate"
        translator = tm.Translator(url, "", "test-model", prompt_profile=tm.PLAMO_PROFILE,
                                   target_language="zh-hant", thinking_style="off")
        yield SimpleNamespace(backend=backend, server=server, translator=translator, configure=configure,
                              source=source, index=index, history=store, url=url)


def test_plamo_http_pfml_context_glossary_and_flusher(plamo_session):
    s = plamo_session
    for number, item in enumerate(("old", "first", "second", "ぶいすぽ"), 1):
        s.history.record(number, item)
    assert s.translator.translate("ぶいすぽ", "ja") == "Translated"
    assert s.translator.last_usage == (42, 3)
    assert s.translator._client is None
    path, payload = s.backend.requests[-1]
    assert path == "/v1/completions"
    assert set(payload) == {"model", "prompt", "stop"}
    assert payload["prompt"] == (
        plamo.BOS + plamo.TAG + "dataset" + plamo.MSG + "translation" +
        plamo.TAG + "context" + plamo.MSG + "Context {source_lang}\nfirst\nsecond" +
        plamo.TAG + "glossary" + plamo.INDEX + "ぶいすぽ" + plamo.ITEM + "VSPO!" +
        plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "ja" + plamo.MSG + "ぶいすぽ" +
        plamo.TAG + "output" + plamo.KEY + "lang" + plamo.VAL + "zh-hant" + plamo.MSG)
    before_flusher = s.history.snapshot()
    url = client.flusher_url(s.server.server_port, "ja", "zh-hant")
    with urlopen(url.replace("$q", quote("日本 & +", safe="")), timeout=3) as result:
        assert json.load(result)["sentences"] == [{"trans": "Translated"}]
    raw = s.backend.requests[-1][1]["prompt"]
    assert "日本 & +" in raw and "first" not in raw
    assert s.history.snapshot() == before_flusher
    assert plamo.TAG + "glossary" not in raw
    # New context count changes the next request without rewriting history.
    settings = s.server.service._settings.get()
    original_history = s.history.snapshot()
    s.server.service.update_settings(replace(settings, context_turns=0, revision=settings.revision+1))
    s.translator.translate("ぶいすぽ", "ja")
    assert "first" not in s.backend.requests[-1][1]["prompt"]
    s.server.service.update_settings(replace(settings, context_turns=1, revision=settings.revision+2))
    s.translator.translate("ぶいすぽ", "ja")
    raw = s.backend.requests[-1][1]["prompt"]
    assert "second" in raw and "first" not in raw
    assert s.history.snapshot() == original_history


def test_plamo_empty_retry_partial_length_and_error_are_request_local(plamo_session):
    s = plamo_session
    s.backend.responses.extend([completion("", pt=10, ct=1), completion("Recovered", pt=10, ct=2)])
    assert s.translator.translate("Original", "ja") == "Recovered"
    assert s.translator.last_usage == (20, 3)
    assert len(s.backend.requests) == 2
    s.backend.responses.extend([completion("Partial", "length"), completion("", pt=10, ct=1),
                                completion(plamo.TAG, pt=10, ct=2)])
    assert s.translator.translate("Original", "ja") == "Partial"
    assert s.translator.last_plamo_warnings == ("PLaMo: generation length limit (finish_reason=length)",)
    assert len(s.backend.requests) == 3
    assert s.translator.translate("Original", "ja") == "Original"
    assert s.translator.last_plamo_warnings == ("PLaMo: empty translation after retry",)
    assert s.translator.last_usage == (20, 3)
    s.backend.responses.append(completion("bad", "content_filter"))
    with pytest.raises(RuntimeError, match="Unexpected PLaMo finish_reason"):
        s.translator.translate("Original", "ja")
    assert s.translator.translate("Original", "ja") == "Translated"
    assert s.translator.last_plamo_warnings == ()


def test_plamo_gateway_cache_refreshes_only_on_committed_revision(plamo_session):
    s = plamo_session
    def prompt_for_term():
        s.translator.translate("ぶいすぽ", "ja")
        return s.backend.requests[-1][1]["prompt"]

    assert plamo.ITEM + "VSPO!" in prompt_for_term()
    with patch.object(glossary.GlossaryIndex, "load", side_effect=AssertionError("unexpected read")), \
         patch.object(glossary.GlossaryIndex, "compile", side_effect=AssertionError("unexpected rebuild")):
        assert s.configure("ぶいすぽ,unconfirmed\n") is None
        assert plamo.ITEM + "VSPO!" in prompt_for_term()
    assert s.configure("ぶいすぽ,New\n", force=True) is None
    assert plamo.ITEM + "New" in prompt_for_term()
    assert s.configure("invalid", force=True)
    assert plamo.TAG + "glossary" not in prompt_for_term()
    assert s.configure("ぶいすぽ,Recovered\n", force=True) is None
    assert plamo.ITEM + "Recovered" in prompt_for_term()



def test_local_gateway_console_relay_http_success_and_failure():
    """Exercise the actual HTTP servers and the relay's model-tab socket."""
    for profile, service_class, make_gateway in (
        (PLAMO_PROFILE, gateway.PlamoService, gateway.make_server),
        (HYMT_PROFILE, hymt_gateway.HymtService, hymt_gateway.make_hymt_server),
    ):
        backend = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
        backend.requests, backend.responses = [], []
        relay = ConsoleRelay()
        output, errors = io.StringIO(), io.StringIO()
        sender, receiver = socket.socketpair()
        with sender, receiver, redirect_stdout(output), redirect_stderr(errors):
            try:
                relay.write("Gateway starting")
                assert output.getvalue() == ""
                relay.start(sender)
                config = GatewaySettings.from_settings({}, profile)
                service = service_class(backend.server_port, "test-model",
                                        settings=config, console_writer=relay.write)
                with serving(backend), serving(make_gateway(0, service)) as server:
                    url = f"http://127.0.0.1:{server.server_port}/translate"
                    with urlopen(url + "?sl=auto&tl=zh-TW&q=" + quote("日本語"), timeout=3) as response:
                        assert json.load(response)["sentences"] == [{"trans": "Translated"}]
                    result = client.request_google(url, "POST 日本語", "ja", "zh-TW", 3)
                    assert result["sentences"] == [{"trans": "Translated"}]
                    # A backend failure must still be an HTTP 502, with the
                    # access record and the error forwarded to the model tab.
                    backend.responses.append({"error": "simulated backend failure"})
                    try:
                        client.request_google(url, "Bad response", "ja", "zh-TW", 3)
                    except RuntimeError as error:
                        assert "HTTP 502:" in str(error)
                    else:
                        raise AssertionError("Expected HTTP 502")
                    # Console output failure must not break a valid translation.
                    def broken_writer(message):
                        raise OSError("console disconnected")
                    service.console_writer = broken_writer
                    assert client.request_google(url, "Still works", "ja", "zh-TW", 3)["sentences"] == [
                        {"trans": "Translated"}]
            finally:
                relay.close()
                sender.shutdown(socket.SHUT_WR)
            with receiver.makefile("rb") as stream:
                messages = [json.loads(line) for line in stream]
        assert output.getvalue() == errors.getvalue() == ""
        assert messages[0] == "Gateway starting"
        assert any("BEGIN PFML3" in m if profile == PLAMO_PROFILE else "BEGIN PROMPT" in m
                   for m in messages)
        assert any("prompt_tokens=42 completion_tokens=3 total_tokens=45" in m for m in messages)
        assert any('"GET /translate?' in m and ' 200 -' in m for m in messages)
        assert any('"POST /translate HTTP/1.0" 200 -' in m for m in messages)
        assert any('"POST /translate HTTP/1.0" 502 -' in m for m in messages)
        assert any("Translation failed:" in m for m in messages)
        if profile == PLAMO_PROFILE:
            assert any(plamo.TAG + "context" + plamo.MSG + "\n" in m for m in messages)


def test_shared_history_is_bounded_and_context_zero_preserves_recent_sources():
    store = history.SourceHistoryStore()
    sources = [f"原文 {i}" for i in range(50)]
    for number, source in enumerate(sources, 1):
        store.record(number, source)
    assert store.snapshot() == tuple(sources[-21:])
    assert store.get_context(sources[-1], 3) == "\n".join(sources[-4:-1])
    store.record(51, "disabled")
    assert store.get_context("disabled", 0) == ""
    store.record(52, "enabled")
    expected = [*sources[-19:], "disabled", "enabled"]
    assert store.snapshot() == tuple(expected)
    assert store.get_context("enabled", 20) == "\n".join(expected[:-1])
    assert store.get_context("disabled", 20) == ""
    store.clear()
    store.record(53, "3")
    store.record(54, "next")
    assert store.snapshot() == ("3", "next")
    assert store.get_context("next", 1) == "3"


def test_history_replay_distinct_identical_text_and_clear():
    store = history.SourceHistoryStore()
    assert store.record(1, "one\ntwo") == "one two"
    assert store.record(1, "one\ntwo") == "one two"
    assert store.snapshot() == ("one two",)
    store.record(2, "one two")
    assert store.get_context("one two", 20) == "one two"
    for segment_id, source in [(1, "one two"), (2, "conflict"), (True, "bad")]:
        with pytest.raises(ValueError):
            store.record(segment_id, source)
    store.clear()
    with pytest.raises(ValueError):
        store.record(2, "one two")
    store.record(3, "new")
    assert store.snapshot() == ("new",)


def test_hymt_gateway_reads_shared_context_glossary_and_extra_targets(monkeypatch, tmp_path):
    store = history.SourceHistoryStore()
    settings, source, index = (tmp_path / name for name in ("settings.json", "terms.txt", "glossary_index.json"))
    source.write_text("ぶい,Short\nぶいすぽ,VSPO!\nｶﾞ,Voiced\nunused,Not sent\n", encoding="utf-8")
    local = {"glossary_path": str(source), "context_turns": 2}
    assert glossary.prepare_glossary_settings(local, {}, index) is None

    def config_for(local, revision):
        return GatewaySettings.from_settings({"llama_cpp_local": local,
            "translation_prompts": {"hymt3": "Translate {source_lang} into {target_lang}."}}, HYMT_PROFILE, revision)

    config = config_for(local, 0)
    def record(action, *, segment_id, text):
        assert action == "history_record"
        store.record(segment_id, text)
        return {"segment_id": segment_id}
    monkeypatch.setattr(tm, "managed_request", record)
    monkeypatch.setattr(tm, "make_openai_client", Mock(side_effect=AssertionError("local client must not use SDK")))
    plamo_t = tm.Translator("http://localhost/translate", "", "plamo", prompt_profile=tm.PLAMO_PROFILE)
    plamo_t.set_context_turns(2)
    for number, text in enumerate(("too old", "unused", "previous"), 1):
        plamo_t.record_source(text, number)

    backend = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
    backend.requests, backend.responses = [], []
    console = Mock()
    service = hymt_gateway.HymtService(backend.server_port, "test-hymt", temperature=.4, max_tokens=128,
                                       settings=config, history_store=store, glossary_output=index,
                                       console_writer=console)
    received = []

    class Recorder(hymt_gateway.HymtHandler):
        def handle_translation(self, fields):
            received.append(dict(fields))
            super().handle_translation(fields)

    with serving(backend), serving(gateway.make_server(0, service, handler=Recorder)) as server:
        t = tm.Translator(f"http://127.0.0.1:{server.server_port}/translate", "", "test-hymt",
                          prompt_profile=tm.HYMT_PROFILE, target_language="zh-hant",
                          system_prompt="GUI prompt must never be sent")
        t.set_context_turns(2)
        current = "ブイスぽ ガ ブイスぽ"
        t.record_source(current, 4)
        backend.responses.extend([completion("translated" + hymt.EOS, pt=12, ct=4)] * 2)
        assert t.translate(current, "ja") == "translated"
        raw = hymt.BOS + hymt.USER + (
            "[Background Information]\nunused\nprevious\n\n"
            "Reference the following translations:\nブイスぽ translates to VSPO!\nガ translates to Voiced\n\n"
            "Translate 日本語 into 繁體中文.\n\n[Source Text]\nブイスぽ ガ ブイスぽ") + hymt.ASSISTANT
        assert backend.requests[-1] == ("/v1/completions", {"model": "test-hymt", "prompt": raw,
                                     "temperature": .4, "max_tokens": 128, "stream": False})
        assert t.last_usage == (12, 4)
        assert received[-1] == {"q": current, "sl": "ja", "tl": "zh-hant"}
        assert t.source_history_snapshot() == ()
        assert t._client is None
        extra = t.with_target_language("en")
        assert extra.translate(current, "ja") == "translated"
        assert backend.requests[-1][1]["prompt"] == raw.replace("繁體中文", "English")
        assert received[-1] == {"q": current, "sl": "ja", "tl": "en"}
        assert store.snapshot() == ("too old", "unused", "previous", current)
        assert any(raw in call.args[0] for call in console.call_args_list)

        # Request-time in-memory reads: the gateway sees the latest store state.
        store.clear()
        store.record(5, "fresh in memory")
        store.record(6, current)
        t.translate(current, "ja")
        assert "[Background Information]\nfresh in memory" in backend.requests[-1][1]["prompt"]
        assert "unused" not in backend.requests[-1][1]["prompt"]

        # A mismatched current source must not receive history.
        t.translate("unrelated", "auto")
        assert "[Background Information]" not in backend.requests[-1][1]["prompt"]
        assert "Reference the following translations:" not in backend.requests[-1][1]["prompt"]

        # Hy-MT3 retains the full language range and the exact Chinese source label.
        t.with_target_language("pt").translate(current, "zh")
        assert "Translate 中文 into Português." in backend.requests[-1][1]["prompt"]
        t.set_context_turns(0)
        service.update_settings(replace(config, revision=1, context_turns=0))
        t.record_source("disabled", 7)
        t.translate("disabled", "ja")
        assert "[Background Information]" not in backend.requests[-1][1]["prompt"]
        t.set_context_turns(2)
        service.update_settings(replace(config, revision=2, context_turns=2))
        t.record_source("enabled", 8)
        t.translate("enabled", "ja")
        assert f"[Background Information]\n{current}\ndisabled" in backend.requests[-1][1]["prompt"]

        # Only the committed glossary revision changes the gateway's cached index.
        source.write_text("ぶいすぽ,New VSPO\n", encoding="utf-8")
        t.translate(current, "ja")
        assert "VSPO!" in backend.requests[-1][1]["prompt"]
        updated = dict(local)
        assert glossary.prepare_glossary_settings(updated, local, index, force=True) is None
        service.update_settings(config_for(updated, 3))
        t.translate(current, "ja")
        assert "New VSPO" in backend.requests[-1][1]["prompt"]
        assert "VSPO!" not in backend.requests[-1][1]["prompt"]

        # Preserve Hy-MT3 single-attempt behavior and token-accounting errors.
        before = len(backend.requests)
        backend.responses.append(completion("", ct=2))
        with pytest.raises(tm.ThinkingBudgetError):
            t.translate(current, "ja")
        assert len(backend.requests) == before + 1
        assert t.last_usage == (42, 2)


def test_plamo_inflight_retry_keeps_original_settings(monkeypatch, tmp_path):
    initial = GatewaySettings.from_settings({"timeout": 5}, PLAMO_PROFILE)
    service = gateway.PlamoService(1234, "model", settings=initial,
                                  history_store=history.SourceHistoryStore())
    observed = []
    def raw_request(host, port, route, body, media_type, timeout):
        observed.append((json.loads(body)["prompt"], timeout))
        if len(observed) == 1:
            service.update_settings(replace(initial, prompt="new context", timeout=20, revision=1))
            return completion("")
        return completion()
    monkeypatch.setattr(gateway, "_request", raw_request)
    assert service.translate("text", "ja", "en")[0] == "Translated"
    assert observed[0] == observed[1]
    assert observed[0][1] == 5
    service.translate("text", "ja", "en")
    assert "new context" in observed[2][0] and observed[2][1] == 20


def test_console_relay_buffers_early_asr_logs(monkeypatch):
    import json
    import os
    import socket
    from livetranslate.asr.diagnostics import ASRConsole, PORT_ENV, TOKEN_ENV
    relay = ConsoleRelay(PORT_ENV, TOKEN_ENV)
    relay.start_receiver()
    for k, v in relay.environment().items():
        monkeypatch.setenv(k, v)
    sender, receiver = socket.socketpair()
    with sender, receiver:
        try:
            console = ASRConsole()
            console.submit("ASR model loading before tab connects")
            console.close_capture()
            relay.start(sender)
            receiver.settimeout(2)
            with receiver.makefile("rb") as stream:
                assert json.loads(stream.readline()) == "ASR model loading before tab connects"
        finally:
            relay.close()


def test_gateway_returns_503_before_managed_backend_ready():
    from urllib.error import HTTPError
    from urllib.request import urlopen
    from unittest.mock import Mock
    from livetranslate.translation.plamo.gateway import make_server
    service = Mock()
    service.translate.return_value = ("Translated", {}, [])
    state = {"translation_ready": False, "translation_failed": False}
    with serving(make_server(0, service)) as server:
        server.startup_status = lambda: dict(state)
        url = f"http://127.0.0.1:{server.server_port}/translate?q=hello&sl=en&tl=ja"
        try:
            urlopen(url, timeout=2)
        except HTTPError as exc:
            assert exc.code == 503
        else:
            raise AssertionError("Loading backend must not receive inference")
        service.translate.assert_not_called()
        state["translation_ready"] = True
        with urlopen(url, timeout=2) as response:
            assert response.status == 200
        service.translate.assert_called_once()


def test_asr_native_fd_capture_and_python_console_separation():
    import json
    import os
    import socket
    import subprocess
    import sys
    from livetranslate.asr.diagnostics import PORT_ENV, TOKEN_ENV
    relay = ConsoleRelay(PORT_ENV, TOKEN_ENV)
    relay.start_receiver()
    sender, receiver = socket.socketpair()
    with sender, receiver:
        try:
            env = {**os.environ, **relay.environment()}
            child = subprocess.run([sys.executable, "-c", """
import os, sys
from livetranslate.asr.diagnostics import ASRConsole
console = ASRConsole()
console.capture_native()
print("Python main console", flush=True)
os.write(1, b"native ASR stdout\\n")
os.write(2, b"native VAD stderr\\n")
console.close_capture()
print("after restore", flush=True)
"""], env=env, capture_output=True, text=True, timeout=8, check=True)
            assert child.stdout == "Python main console\nafter restore\n"
            assert child.stderr == ""
            relay.start(sender)
            receiver.settimeout(2)
            with receiver.makefile("rb") as stream:
                messages = {json.loads(stream.readline()), json.loads(stream.readline())}
            assert messages == {"[native stdout] native ASR stdout", "[native stderr] native VAD stderr"}
        finally:
            relay.close()

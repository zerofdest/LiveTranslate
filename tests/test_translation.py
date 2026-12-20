"""Real translator request paths, local gateway and backend context contracts."""
import json
from dataclasses import replace
import threading
from contextlib import contextmanager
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
                                  history_path=tmp_path / "history.txt",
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
    history_path, settings = tmp_path / "history.txt", tmp_path / "settings.json"
    history.clear_history(history_path)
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
                                  history_path=history_path, glossary_output=index)
    with serving(backend), serving(gateway.make_server(0, service)) as server:
        url = f"http://127.0.0.1:{server.server_port}/translate"
        translator = tm.Translator(url, "", "test-model", prompt_profile=tm.PLAMO_PROFILE,
                                   target_language="zh-hant", thinking_style="off")
        yield SimpleNamespace(backend=backend, server=server, translator=translator, configure=configure,
                              source=source, index=index, history=history_path, url=url)


def test_plamo_http_pfml_context_glossary_and_flusher(plamo_session):
    s = plamo_session
    for item in ("old", "first", "second", "ぶいすぽ"):
        history.record_source(item, s.history)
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
    url = client.flusher_url(s.server.server_port, "ja", "zh-hant")
    with urlopen(url.replace("$q", quote("日本 & +", safe="")), timeout=3) as result:
        assert json.load(result)["sentences"] == [{"trans": "Translated"}]
    raw = s.backend.requests[-1][1]["prompt"]
    assert "日本 & +" in raw and "first" not in raw
    assert plamo.TAG + "glossary" not in raw
    # New context count changes the next request without rewriting history.
    settings = s.server.service._settings.get()
    original_history = s.history.read_bytes()
    s.server.service.update_settings(replace(settings, context_turns=0, revision=settings.revision+1))
    s.translator.translate("ぶいすぽ", "ja")
    assert "first" not in s.backend.requests[-1][1]["prompt"]
    s.server.service.update_settings(replace(settings, context_turns=1, revision=settings.revision+2))
    s.translator.translate("ぶいすぽ", "ja")
    raw = s.backend.requests[-1][1]["prompt"]
    assert "second" in raw and "first" not in raw
    assert s.history.read_bytes() == original_history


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


def test_shared_history_is_bounded_and_context_zero_preserves_recent_sources(tmp_path):
    path = tmp_path / "source_history.txt"
    sources = [f"原文 {i}" for i in range(50)]
    for source in sources:
        history.record_source(source, path)
    assert path.read_text(encoding="utf-8").splitlines() == sources[-21:]
    assert history.read_source_history(sources[-1], 3, path) == "\n".join(sources[-4:-1])
    history.record_source("disabled", path)
    assert history.read_source_history("disabled", 0, path) == ""
    history.record_source("enabled", path)
    expected = [*sources[-19:], "disabled", "enabled"]
    assert path.read_text(encoding="utf-8").splitlines() == expected
    assert history.read_source_history("enabled", 20, path) == "\n".join(expected[:-1])
    assert history.read_source_history("disabled", 20, path) == ""
    history.clear_history(path)
    history.record_source("3", path)
    history.record_source("next", path)
    assert path.read_text() == "3\nnext\n"
    assert history.read_source_history("next", 1, path) == "3"

def test_hymt_gateway_reads_shared_context_glossary_and_extra_targets(monkeypatch, tmp_path):
    path = tmp_path / "source_history.txt"
    settings, source, index = (tmp_path / name for name in ("settings.json", "terms.txt", "glossary_index.json"))
    source.write_text("ぶい,Short\nぶいすぽ,VSPO!\nｶﾞ,Voiced\nunused,Not sent\n", encoding="utf-8")
    local = {"glossary_path": str(source), "context_turns": 2}
    assert glossary.prepare_glossary_settings(local, {}, index) is None

    def config_for(local, revision):
        return GatewaySettings.from_settings({"llama_cpp_local": local,
            "translation_prompts": {"hymt3": "Translate {source_lang} into {target_lang}."}}, HYMT_PROFILE, revision)

    config = config_for(local, 0)
    monkeypatch.setattr(tm, "record_source", lambda text: history.record_source(text, path))
    monkeypatch.setattr(tm, "make_openai_client", Mock(side_effect=AssertionError("local client must not use SDK")))
    plamo_t = tm.Translator("http://localhost/translate", "", "plamo", prompt_profile=tm.PLAMO_PROFILE)
    plamo_t.set_context_turns(2)
    for text in ("too old", "unused", "previous"):
        plamo_t.record_source(text)

    backend = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
    backend.requests, backend.responses = [], []
    console = Mock()
    service = hymt_gateway.HymtService(backend.server_port, "test-hymt", temperature=.4, max_tokens=128,
                                       settings=config, history_path=path, glossary_output=index,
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
        t.record_source(current)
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
        assert path.read_text(encoding="utf-8").splitlines() == ["too old", "unused", "previous", current]
        assert any(raw in call.args[0] for call in console.call_args_list)

        # Request-time reads, not snapshots: modify disk after the GUI has recorded the source.
        history.clear_history(path)
        history.record_source("fresh on disk", path)
        history.record_source(current, path)
        t.translate(current, "ja")
        assert "[Background Information]\nfresh on disk" in backend.requests[-1][1]["prompt"]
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
        t.record_source("disabled")
        t.translate("disabled", "ja")
        assert "[Background Information]" not in backend.requests[-1][1]["prompt"]
        t.set_context_turns(2)
        service.update_settings(replace(config, revision=2, context_turns=2))
        t.record_source("enabled")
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
                                  history_path=tmp_path / "history.txt")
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

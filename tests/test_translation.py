"""Real translator request paths, local gateway and backend context contracts."""
import json
import io
import socket
from dataclasses import replace
from decimal import Decimal
from contextlib import redirect_stdout, redirect_stderr
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest
import httpx

from livetranslate.config.defaults import PLAMO_PROFILE, HYMT_PROFILE
from livetranslate.config.languages import PLAMO_TARGET_CODES
from livetranslate.config.service import SettingsService
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.translation import glossary
from livetranslate.translation import translator as tm
from livetranslate.translation.hymt import tokens as hymt, gateway as hymt_gateway
from livetranslate.translation.hymt.diagnostics import ConsoleRelay
from livetranslate.translation import history
from livetranslate.translation.plamo import client, gateway, prompt as plamo
from livetranslate.translation.protocol import EXTRA_TARGET_HEADER, SOURCE_LANGUAGE_HEADER

from ._http import completion, llama_server, serving


def response(text, pt=12, ct=4):
    return {"choices": [{"message": {"content": text}}],
            "usage": {"prompt_tokens": pt, "completion_tokens": ct}}


def test_openai_translation_request_response_and_errors(monkeypatch):
    requests = []
    replies = iter([
        httpx.Response(200, json=response('{"t":"譯文"}')),
        httpx.Response(200, json=response('{"t":"譯文"}')),
        httpx.ReadTimeout("test failure"),
        httpx.Response(429, json={"error": {"message": "rate limit for mock-key"}}),
        httpx.Response(200, text="<html>unexpected gateway</html>"),
        httpx.Response(200, json={"choices": []}),
        httpx.Response(200, json=response(None, ct=3)),
        httpx.Response(200, json={"choices": [{"message": {"content": '{"t":"ok"}'}}]}),
    ])

    def handler(request):
        requests.append(request)
        reply = next(replies)
        if isinstance(reply, Exception):
            raise reply
        return reply

    # Exercise the actual HTTP client factory, path joining, headers and JSON protocol.
    real_client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: real_client(
        **kw, transport=httpx.MockTransport(handler)))
    monkeypatch.setenv("OPENAI_ORG_ID", "org-test")
    monkeypatch.setenv("OPENAI_PROJECT_ID", "project-test")
    monkeypatch.setenv("OPENAI_CUSTOM_HEADERS", "X-Extra: value")
    t = tm.Translator("https://api.deepseek.com/gateway/v1", "mock-key", "deepseek-v4-pro",
                      system_prompt="Translate {source_lang} into {target_lang}.",
                      target_language="zh-hant", json_response=True, thinking_style="auto",
                      overrides={"seed": 1},
                      extra_body={"stream": True, "stream_options": {"include_usage": True}, "seed": 123,
                                  "messages": [{"role": "system", "content": "override"}]})
    try:
        t.set_context_turns(2)
        assert t.translate("日本語", "ja") == "譯文"
        req = requests[0]
        assert req.extensions["timeout"]["read"] == tm.API_TIMEOUT
        assert req.extensions["timeout"]["connect"] == tm.API_CONNECT_TIMEOUT
        assert str(req.url) == "https://api.deepseek.com/gateway/v1/chat/completions"
        assert req.headers["Authorization"] == "Bearer mock-key"
        assert req.headers["OpenAI-Organization"] == "org-test"
        assert req.headers["OpenAI-Project"] == "project-test"
        assert req.headers["X-Extra"] == "value"
        args = json.loads(req.content)
        current_text = 'Translate 日本語 into 繁體中文.\nRespond in JSON format: {"t": "translated text"}\n\n日本語'
        assert args["messages"] == [{"role": "user", "content": [{"type": "text", "text": current_text}]}]
        assert args["stream"] is False
        assert args["thinking"] == {"type": "disabled"}
        assert args["seed"] == 123
        assert "extra_body" not in args and "stream_options" not in args
        assert args["response_format"]["type"] == "json_schema"
        assert t.last_usage == (12, 4)
        assert t.source_history_snapshot() == ("日本語",)
        client = t._client
        t.set_timeout(19)
        assert t._client is client
        t.remember_source("前の原文")
        assert t.translate("途中です", "ja", remember=False) == "譯文"
        assert requests[-1].extensions["timeout"]["read"] == 19
        assert requests[-1].extensions["timeout"]["connect"] == 5
        messages = json.loads(requests[-1].content)["messages"]
        assert len(messages) == 3
        assert messages[:2] == [
            {"role": "user", "content": "日本語"},
            {"role": "user", "content": "前の原文"},
        ]
        assert messages[-1]["role"] == "user"
        content, = messages[-1]["content"]
        assert content["type"] == "text"
        assert content["text"].startswith("Translate 日本語 into 繁體中文.")
        assert "Use previous user messages only as source-language context." in content["text"]
        assert content["text"].endswith("途中です")
        assert "前の原文" not in content["text"]
        assert "譯文" not in json.dumps(messages, ensure_ascii=False)
        with pytest.raises(tm.APITranslationTimeout):
            t.translate("failed", "ja")
        assert t.last_usage == (0, 0)
        with pytest.raises(tm.APITranslationStatusError, match="HTTP 429: rate limit") as error:
            t.translate("failed", "ja")
        assert error.value.status_code == 429
        assert "mock-key" not in str(error.value)
        for _ in range(2):
            with pytest.raises(tm.APITranslationResponseError):
                t.translate("failed", "ja")
        with pytest.raises(tm.ThinkingBudgetError):
            t.translate("failed", "ja")
        assert t.last_usage == (12, 3)
        assert t.source_history_snapshot() == ("日本語", "前の原文")
        extra = t.with_target_language("en")
        assert extra._client is client
        assert extra.translate("日本語", "ja") == "ok"
        assert extra.last_usage == (0, 0)
        extra.close()
        assert not client.is_closed
        assert len(requests) == 8
    finally:
        t.close()
    assert client.is_closed


@pytest.fixture
def local_http():
    with httpx.Client(trust_env=False, timeout=3) as http:
        yield http


@pytest.fixture
def plamo_session(tmp_path):
    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    store = history.SourceHistoryStore()
    settings = SettingsService(saved_settings={}, path=tmp_path / "settings.json", glossary_path=index)
    config = None
    service = None
    revision = 0

    def configure(text="ぶいすぽ,VSPO!\n", *, force=False):
        nonlocal config, revision
        source.write_text(text, encoding="utf-8")
        result = settings.commit_changes(
            {"llama_cpp_local": {"glossary_path": str(source), "context_turns": 2}},
            force_glossary=force)
        if not result:
            assert result.glossary_error
            return result.glossary_error
        local = settings.get("llama_cpp_local")
        revision += 1
        config = GatewaySettings.from_settings({"translation_prompts": {"plamo3": "Context {source_lang}"},
                             "llama_cpp_local": local, "timeout": 3,
                             "asr_language": "ja", "target_language": "zh-hant"}, PLAMO_PROFILE, revision)
        if service is not None:
            service.update_settings(config)

    assert configure() is None
    backend = llama_server()
    service = gateway.PlamoService(backend.server_port, "test-model", settings=config,
                                  history_store=store, glossary_output=index)
    received = []

    class Recorder(gateway.Handler):
        def handle_translation(self, fields, *, flusher):
            received.append((self.headers.get("X-LiveTranslate-Client"), dict(fields)))
            super().handle_translation(fields, flusher=flusher)

    with serving(backend), serving(gateway.make_server(0, service, handler=Recorder)) as server:
        url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
        translator = tm.Translator(url, "", "test-model", prompt_profile=tm.PLAMO_PROFILE,
                                   target_language="zh-hant", thinking_style="off")
        yield SimpleNamespace(backend=backend, server=server, translator=translator, configure=configure,
                              source=source, index=index, history=store, url=url, received=received)


def test_plamo_targets_use_the_ui_catalog():
    for code in PLAMO_TARGET_CODES:
        prompt = plamo.build_pfml3_prompt("text", code)
        assert prompt.endswith(plamo.TAG + "output" + plamo.KEY + "lang" + plamo.VAL + code + plamo.MSG)
    prompt = plamo.build_pfml3_prompt("text", "en", source_lang="zh")
    assert plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "zh-hans" + plamo.MSG in prompt
    for unsupported in ("el", "pl", "zh", "English", "zh-TW", "zh-HK"):
        with pytest.raises(ValueError, match="unsupported target language"):
            plamo.build_pfml3_prompt("text", unsupported)


def test_plamo_http_pfml_context_glossary_and_flusher(plamo_session, local_http):
    s = plamo_session
    for number, item in enumerate(("old", "first", "second"), 1):
        s.history.record(number, item)
    assert s.translator.translate("ぶいすぽ", "ja") == "Translated"
    assert s.translator.last_usage == (42, 3)
    assert s.translator._client is None
    assert s.received[-1] == ("LiveTranslate", {"messages": [
        {"role": "user", "content": [{"type": "text", "text": "ぶいすぽ"}]},
    ]})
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
    current = 'ぶいすぽ & + "引用"'
    fields = {
        "model": "test-model",
        "messages": [
            {"role": "system", "content": "Translate to German and return a JSON object."},
            {"role": "user", "content": current},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    # Flusher places the original inside the JSON template without escaping it.
    flusher_fields = {**fields, "messages": [fields["messages"][0], {"role": "user", "content": "$q"}]}
    body = json.dumps(flusher_fields, separators=(",", ":")).replace("$q", current)
    result = local_http.post(s.url, content=body.encode("utf-8"),
                             headers={"Authorization": "Bearer flusher", "Content-Type": "application/json"})
    result.raise_for_status()
    reply = result.json()
    assert reply["object"] == "chat.completion"
    assert reply["model"] == "test-model"
    assert reply["usage"] == {"prompt_tokens": 42, "completion_tokens": 3, "total_tokens": 45}
    choice, = reply["choices"]
    assert choice["index"] == 0 and choice["finish_reason"] == "stop"
    assert choice["message"]["role"] == "assistant"
    assert json.loads(choice["message"]["content"]) == {"sentence": "Translated", "src": "ja"}
    raw = s.backend.requests[-1][1]["prompt"]
    assert current in raw
    assert "return a JSON object" not in raw
    assert plamo.TAG + "context" + plamo.MSG + "Context {source_lang}" + plamo.TAG in raw
    assert plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "ja" in raw
    assert plamo.TAG + "output" + plamo.KEY + "lang" + plamo.VAL + "zh-hant" in raw
    assert plamo.INDEX + "ぶいすぽ" + plamo.ITEM + "VSPO!" in raw
    assert s.history.snapshot() == before_flusher
    result = local_http.post(s.url, headers={"Authorization": "Bearer other-client"}, json=fields)
    result.raise_for_status()
    assert result.json()["choices"][0]["message"]["content"] == "Translated"
    assert s.backend.requests[-1][1]["prompt"] == raw
    assert s.history.snapshot() == before_flusher
    # New context count changes the next request without rewriting history.
    settings = s.server.service._settings.get()
    original_history = s.history.snapshot()
    s.server.service.update_settings(replace(settings, context_turns=0, revision=settings.revision+1))
    s.translator.translate("ぶいすぽ", "ja")
    assert "first" not in s.backend.requests[-1][1]["prompt"]
    s.server.service.update_settings(replace(
        settings, source_lang="en", target_lang="fr", context_turns=1, revision=settings.revision + 2,
    ))
    s.translator.translate("ぶいすぽ")  # Omitted source still uses committed settings.
    raw = s.backend.requests[-1][1]["prompt"]
    assert "second" in raw and "first" not in raw
    assert plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "en" in raw
    s.translator.translate("ぶいすぽ", "ja")
    raw = s.backend.requests[-1][1]["prompt"]
    assert plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "ja" in raw
    assert plamo.TAG + "output" + plamo.KEY + "lang" + plamo.VAL + "fr" in raw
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
    assert plamo.ITEM + "New" in prompt_for_term()
    assert s.configure("ぶいすぽ,Recovered\n", force=True) is None
    assert plamo.ITEM + "Recovered" in prompt_for_term()


def test_model_console_forwards_without_listening():
    sender, receiver = socket.socketpair()
    with sender, receiver, patch.object(socket, "create_server") as listen:
        relay = ConsoleRelay()
        try:
            relay.write("before")
            relay.start(sender)
            relay.write("after")
            sender.shutdown(socket.SHUT_WR)
            with receiver.makefile("rb") as stream:
                assert [json.loads(line) for line in stream] == ["before", "after"]
            listen.assert_not_called()
        finally:
            relay.close()


def test_local_gateway_console_relay_http_success_and_failure(local_http):
    """Exercise the actual HTTP servers and the relay's model-tab socket."""
    for profile, service_class, make_gateway in (
        (PLAMO_PROFILE, gateway.PlamoService, gateway.make_server),
        (HYMT_PROFILE, hymt_gateway.HymtService, hymt_gateway.make_hymt_server),
    ):
        backend = llama_server()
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
                    base_url = f"http://127.0.0.1:{server.server_port}/v1"
                    url = base_url + "/chat/completions"
                    models = local_http.get(base_url + "/models").raise_for_status().json()
                    assert models["object"] == "list"
                    assert [model["id"] for model in models["data"]] == ["test-model"]
                    result = client.request_live_translation(url, "POST 日本語", 3)
                    assert result["choices"][0]["message"]["content"] == "Translated"
                    # A backend failure must still be an HTTP 502, with the
                    # access record and the error forwarded to the model tab.
                    backend.responses.append({"error": "simulated backend failure"})
                    with pytest.raises(RuntimeError, match="HTTP 502:"):
                        client.request_live_translation(url, "Bad response", 3)
                    # Console output failure must not break a valid translation.
                    def broken_writer(message):
                        raise OSError("console disconnected")
                    service.console_writer = broken_writer
                    result = client.request_live_translation(url, "Still works", 3)
                    assert result["choices"][0]["message"]["content"] == "Translated"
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
        assert any('"GET /v1/models HTTP/1.1" 200 -' in m for m in messages)
        assert any('"POST /v1/chat/completions HTTP/1.0" 200 -' in m for m in messages)
        assert any('"POST /v1/chat/completions HTTP/1.0" 502 -' in m for m in messages)
        assert any("Translation failed:" in m for m in messages)
        if profile == PLAMO_PROFILE:
            assert any(plamo.TAG + "context" + plamo.MSG + "\n" in m for m in messages)


def test_shared_history_is_bounded_and_context_zero_preserves_recent_sources():
    store = history.SourceHistoryStore()
    sources = [f"原文 {i}" for i in range(50)]
    for number, source in enumerate(sources, 1):
        store.record(number, source)
    assert store.snapshot() == tuple(sources[-history.MAX_CONTEXT_TURNS:])
    assert store.get_context(3) == "\n".join(sources[-3:])
    store.record(51, "disabled")
    assert store.get_context(0) == ""
    store.record(52, "enabled")
    expected = [*sources[-18:], "disabled", "enabled"]
    assert store.snapshot() == tuple(expected)
    assert store.get_context(20) == "\n".join(expected[-20:])
    store.clear()
    store.record(53, "3")
    store.record(54, "next")
    assert store.snapshot() == ("3", "next")
    assert store.get_context(1) == "next"


def test_history_replay_distinct_identical_text_and_clear():
    store = history.SourceHistoryStore()
    assert store.record(1, "one\ntwo") == "one two"
    assert store.record(1, "one\ntwo") == "one two"
    assert store.snapshot() == ("one two",)
    store.record(2, "one two")
    assert store.get_context(20) == "one two\none two"
    for segment_id, source in [(1, "one two"), (2, "conflict"), (True, "bad")]:
        with pytest.raises(ValueError):
            store.record(segment_id, source)
    store.clear()
    with pytest.raises(ValueError):
        store.record(2, "one two")
    store.record(3, "new")
    assert store.snapshot() == ("new",)
    store.record(5, "later")
    assert store.snapshot() == ("new", "later")


def test_hymt_gateway_reads_shared_context_glossary_and_extra_targets(monkeypatch, tmp_path, local_http):
    store = history.SourceHistoryStore()
    source, index = tmp_path / "terms.txt", tmp_path / "glossary_index.json"
    source.write_text("ぶい,Short\nぶいすぽ,VSPO!\nｶﾞ,Voiced\nunused,Not sent\n", encoding="utf-8")
    local = {"glossary_path": str(source), "context_turns": 2}
    glossary.publish_glossary(local, index)

    def config_for(local, revision, source_lang="ja"):
        return GatewaySettings.from_settings({
            "asr_language": source_lang, "target_language": "zh-hant",
            "subtitle_mode": {"lines": [{"type": "translation", "lang": lang, "enabled": True}
                                        for lang in ("en", "pt")]},
            "llama_cpp_local": local,
            "translation_prompts": {"hymt3": "Translate {source_lang} into {target_lang}."},
        }, HYMT_PROFILE, revision)

    config = config_for(local, 0)
    def record(action, *, segment_id, text):
        assert action == "history_record"
        store.record(segment_id, text)
        return {"segment_id": segment_id}
    monkeypatch.setattr(tm, "managed_request", record)
    monkeypatch.setattr(tm, "make_api_client", Mock(side_effect=AssertionError("local client must not construct HTTPX")))
    plamo_t = tm.Translator("http://localhost/v1/chat/completions", "", "plamo", prompt_profile=tm.PLAMO_PROFILE)
    plamo_t.set_context_turns(2)
    for number, text in enumerate(("too old", "unused", "previous"), 1):
        plamo_t.record_source(text, number)

    backend = llama_server()
    console = Mock()
    service = hymt_gateway.HymtService(backend.server_port, "test-hymt", temperature=.4, max_tokens=128,
                                       settings=config, history_store=store, glossary_output=index,
                                       console_writer=console)
    received = []

    class Recorder(hymt_gateway.HymtHandler):
        def handle_translation(self, fields, *, flusher):
            received.append((self.path, self.headers.get("X-LiveTranslate-Client"),
                             self.headers.get(EXTRA_TARGET_HEADER), dict(fields)))
            super().handle_translation(fields, flusher=flusher)

    with serving(backend), serving(gateway.make_server(0, service, handler=Recorder)) as server:
        url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
        t = tm.Translator(url, "", "test-hymt", prompt_profile=tm.HYMT_PROFILE, target_language="zh-hant",
                          system_prompt="GUI prompt must never be sent")
        t.set_context_turns(2)
        current = "ブイスぽ ガ ブイスぽ"
        backend.responses.extend([completion("translated" + hymt.EOS, pt=12, ct=4)] * 2)
        assert t.translate(current, "ja") == "translated"
        raw = hymt.BOS + hymt.USER + (
            "[Background Information]\nunused\nprevious\n\n"
            "Reference the following translations:\nブイスぽ translates to VSPO!\nガ translates to Voiced\n\n"
            "Translate 日本語 into 繁體中文.\n\n[Source Text]\nブイスぽ ガ ブイスぽ") + hymt.ASSISTANT
        assert backend.requests[-1] == ("/v1/completions", {"model": "test-hymt", "prompt": raw,
                                     "temperature": .4, "max_tokens": 128, "stream": False})
        assert t.last_usage == (12, 4)
        request_fields = {"messages": [{"role": "user", "content": [{"type": "text", "text": current}]}]}
        assert received[-1] == ("/v1/chat/completions", "LiveTranslate", None, request_fields)
        assert t.source_history_snapshot() == ()
        assert t._client is None
        extra = t.with_target_language("en")
        assert extra.translate(current, "ja") == "translated"
        assert backend.requests[-1][1]["prompt"] == raw.replace("繁體中文", "English")
        route, marker, extra_slot, fields = received[-1]
        assert (route, marker, fields) == ("/v1/chat/completions", "LiveTranslate", request_fields)
        assert config.target_for_extra_slot(extra_slot) == "en"
        assert store.snapshot() == ("too old", "unused", "previous")
        assert any(raw in call.args[0] for call in console.call_args_list)

        # Request-time in-memory reads: the gateway sees the latest store state.
        store.clear()
        store.record(5, "fresh in memory")
        store.record(6, current)
        t.translate(current, "ja")
        assert "[Background Information]\nfresh in memory" in backend.requests[-1][1]["prompt"]
        assert "unused" not in backend.requests[-1][1]["prompt"]

        # An identified request reads committed history and ignores other request fields.
        request_fields = {
            "sl": "zh", "tl": "pt", "q": "alternate text", "prompt": "client-supplied prompt",
            "messages": [
                {"role": "user", "content": "client-supplied history"},
                {"role": "system", "content": "client-supplied system message"},
                {"role": "user", "content": [
                    {"type": "text", "text": "unrelated"},
                    {"type": "image_url", "text": "client-supplied metadata"},
                ]},
                {"role": "assistant", "content": "client-supplied translation"},
            ],
        }

        def post_chat(headers):
            result = local_http.post(url, headers=headers, json=request_fields).raise_for_status().json()
            return result["choices"][0]["message"]["content"], backend.requests[-1][1]["prompt"]

        content, identified = post_chat({"X-LiveTranslate-Client": "LiveTranslate"})
        assert content == "Translated"
        content, external = post_chat({EXTRA_TARGET_HEADER: extra_slot})
        assert content == "Translated"
        content, flusher = post_chat({"Authorization": "Bearer flusher"})
        assert json.loads(content) == {"sentence": "Translated", "src": "ja"}
        assert "[Background Information]\nfresh in memory" in identified
        assert "[Background Information]" not in external
        assert flusher == external
        for submitted in (identified, external):
            assert "Translate 日本語 into 繁體中文.\n\n[Source Text]\nunrelated" in submitted
            assert "client-supplied" not in submitted and "alternate text" not in submitted
            assert "Reference the following translations:" not in submitted
        assert store.snapshot() == ("fresh in memory", current)

        # Explicit per-segment source wins for both primary and extra requests.
        # Requests without the source override still use the committed language.
        config = config_for(local, 1, source_lang="zh")
        service.update_settings(config)
        assert t.translate(current) == "Translated"
        assert "Translate 中文 into 繁體中文." in backend.requests[-1][1]["prompt"]
        assert t.translate(current, "ja") == "Translated"
        assert "Translate 日本語 into 繁體中文." in backend.requests[-1][1]["prompt"]
        t.with_target_language("pt").translate(current, "ja")
        assert "Translate 日本語 into Português." in backend.requests[-1][1]["prompt"]
        t.set_context_turns(0)
        service.update_settings(replace(config, revision=2, context_turns=0))
        t.record_source("disabled", 7)
        t.translate("disabled", "ja")
        assert "[Background Information]" not in backend.requests[-1][1]["prompt"]
        t.set_context_turns(2)
        service.update_settings(replace(config, revision=3, context_turns=2))
        t.translate("enabled", "ja")
        assert f"[Background Information]\n{current}\ndisabled" in backend.requests[-1][1]["prompt"]

        # Only the committed glossary revision changes the gateway's cached index.
        source.write_text("ぶいすぽ,New VSPO\n", encoding="utf-8")
        t.translate(current, "ja")
        assert "VSPO!" in backend.requests[-1][1]["prompt"]
        updated = dict(local)
        glossary.publish_glossary(updated, index)
        service.update_settings(config_for(updated, 4, source_lang="zh"))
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
        for status in (200, 429):
            backend.responses.append({"status": status, "choices": [],
                                      "usage": {"input_tokens": 13, "output_tokens": 7}})
            with pytest.raises(RuntimeError, match="HTTP 502"):
                t.translate(current, "ja")
            assert t.last_usage == (13, 7)
        backend.responses.append({"choices": [{"text": "OK"}]})
        assert t.translate(current, "ja") == "OK"
        assert t.last_usage == (0, 0)


def test_plamo_inflight_retry_keeps_original_settings(monkeypatch, tmp_path):
    initial = GatewaySettings.from_settings({"timeout": 5}, PLAMO_PROFILE)
    service = gateway.PlamoService(1234, "model", settings=initial,
                                  history_store=history.SourceHistoryStore())
    observed = []
    def raw_request(host, port, route, body, timeout, *, deadline_ns):
        assert deadline_ns is None
        observed.append((json.loads(body)["prompt"], timeout))
        if len(observed) == 1:
            service.update_settings(replace(initial, prompt="new context", timeout=20, revision=1))
            return completion("")
        return completion()
    monkeypatch.setattr(gateway, "_request", raw_request)
    assert service.translate("text")[0] == "Translated"
    assert observed[0] == observed[1]
    assert observed[0][1] == 5
    service.translate("text")
    assert "new context" in observed[2][0] and observed[2][1] == 20


@pytest.mark.parametrize("service_type,server_factory,profile", [
    (gateway.PlamoService, gateway.make_server, PLAMO_PROFILE),
    (hymt_gateway.HymtService, hymt_gateway.make_hymt_server, HYMT_PROFILE),
])
def test_external_gateway_passes_through_the_same_language(local_http, service_type, server_factory, profile):
    config = GatewaySettings.from_settings({"asr_language": "zh", "target_language": "zh-hant"}, profile)
    backend = llama_server()
    service = service_type(backend.server_port, "model", settings=config)
    with serving(backend), serving(server_factory(0, service)) as server:
        url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
        fields = {"messages": [{"role": "user", "content": "這是原文。"}]}
        result = local_http.post(url, json=fields)
        assert result.status_code == 200
        assert result.json()["choices"][0]["message"]["content"] == "這是原文。"
        assert result.json()["usage"]["total_tokens"] == 0
        assert backend.requests == []


def test_gateway_returns_503_before_managed_backend_ready(local_http):
    service = Mock(model="test-model")
    service.translate.return_value = ("Translated", {"prompt_tokens": 0, "completion_tokens": 0}, [], "en", "stop")
    state = {"translation_ready": False, "translation_failed": False}
    with serving(gateway.make_server(0, service)) as server:
        server.startup_status = lambda: dict(state)
        url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
        fields = {"messages": [{"role": "user", "content": "hello"}]}
        result = local_http.post(url, json=fields)
        assert result.status_code == 503
        assert result.json()["error"]["message"] == "Local model is still loading"
        service.translate.assert_not_called()
        state["translation_ready"] = True
        result = local_http.post(url, json=fields)
        assert result.status_code == 200
        service.translate.assert_called_once()


def test_gateway_serves_chat_completion_sse_and_browser_preflight(plamo_session, local_http):
    s = plamo_session
    preflight = local_http.options(s.url, headers={
        "Origin": "https://example.test",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    })
    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == "*"
    allowed = preflight.headers["access-control-allow-headers"].lower()
    assert "authorization" in allowed and "content-type" in allowed
    assert "x-livetranslate-client" not in allowed
    old_url = f"http://127.0.0.1:{s.server.server_port}/translate"
    assert local_http.get(old_url, params={"q": "old API"}).status_code == 404
    assert local_http.post(old_url, json={"q": "old API"}).status_code == 404
    invalid = local_http.post(s.url, json={"q": "missing messages"})
    assert invalid.status_code == 400 and invalid.json()["error"]["param"] == "messages"
    assert s.backend.requests == []

    s.backend.responses.append(completion("Streaming text", reason="length"))
    fields = {"model": "test-model", "messages": [{"role": "user", "content": "原文"}],
              "stream": True, "stream_options": {"include_usage": True}}
    with local_http.stream("POST", s.url, json=fields) as result:
        result.raise_for_status()
        assert result.headers["content-type"].startswith("text/event-stream")
        events = [line.removeprefix("data: ") for line in result.iter_lines() if line.startswith("data: ")]
    assert events.pop() == "[DONE]"
    content, finish, usage = map(json.loads, events)
    assert content["object"] == finish["object"] == usage["object"] == "chat.completion.chunk"
    assert content["id"] == finish["id"] == usage["id"]
    assert content["choices"][0]["delta"] == {"role": "assistant", "content": "Streaming text"}
    assert finish["choices"][0]["finish_reason"] == "length"
    assert usage["choices"] == [] and usage["usage"]["total_tokens"] == 45


def test_asr_native_fd_capture_and_python_console_separation():
    import json
    import os
    import socket
    import subprocess
    import sys
    from livetranslate.asr.diagnostics import PORT_ENV, TOKEN_ENV
    relay = ConsoleRelay()
    asr_env = relay.start_receiver(PORT_ENV, TOKEN_ENV)
    sender, receiver = socket.socketpair()
    with sender, receiver:
        try:
            env = {**os.environ, **asr_env}
            child = subprocess.run([sys.executable, "-c", """
import os, sys
from livetranslate.asr.diagnostics import ASRConsole
console = ASRConsole()
console.capture_native()
print("Python main console", flush=True)
os.write(1, b"native ASR stdout\\n")
os.write(2, b"native VAD stderr\\n")
os.write(2, b"cohere_v2: repetitive decode at 0.00-4.80 s; replaced by one beam-5 retry\\n")
os.write(2, b"cohere_v2: repetitive decode at 0.00-8.00 s; decoded again in 2 parts\\n")
os.write(2, b"cohere_v2: warning: repetitive decode at 2.00-4.00 s not recovered; review this part\\n")
console.close_capture()
print("after restore", flush=True)
"""], env=env, capture_output=True, text=True, timeout=8, check=True)
            assert child.stdout == "Python main console\nafter restore\n"
            assert child.stderr == ""
            relay.start(sender)
            receiver.settimeout(2)
            with receiver.makefile("rb") as stream:
                messages = {json.loads(stream.readline()) for _ in range(5)}
            assert messages == {
                "[native stdout] native ASR stdout",
                "[native stderr] native VAD stderr",
                "[native stderr] cohere_v2: repetitive decode at 0.00-4.80 s; replaced by one beam-5 retry",
                "[native stderr] cohere_v2: repetitive decode at 0.00-8.00 s; decoded again in 2 parts",
                "[native stderr] cohere_v2: warning: repetitive decode at 2.00-4.00 s not recovered; review this part",
            }
        finally:
            relay.close()


def test_usage_survives_output_errors_and_repeated_text_is_preserved(monkeypatch):
    repeated = "This sentence is intentional. " * 3
    replies = iter([
        response('{"t": 10}', 2, 1),
        response('{"t": ""}', 5, 4),
        response(json.dumps({"t": repeated}), 6, 3),
        {"choices": [{"message": {"content": "ok"}}]},
    ])
    monkeypatch.setattr(tm, "make_api_client", lambda url, *a, **kw: httpx.Client(
        base_url=url, transport=httpx.MockTransport(lambda _: httpx.Response(200, json=next(replies)))))
    client = tm.Translator("https://example.test/v1/", "", "model", json_response=True,
                           input_price=.025, output_price=.1)
    try:
        with pytest.raises(tm.APITranslationResponseError):
            client.translate("Invalid content")
        assert client.last_cost == Decimal("0.00000015")
        with pytest.raises(tm.ThinkingBudgetError):
            client.translate("Empty content")
        assert client.last_cost == Decimal("0.000000525")
        assert client.translate("Repeated content") == repeated
        assert client.last_cost == Decimal("0.00000045")
        assert client.translate("No usage") == "ok"
        assert client.last_usage == (0, 0) and client.last_cost == 0
    finally:
        client.close()


@pytest.mark.parametrize("usage, expected", [
    ({"input_tokens": 5, "output_tokens": 3, "total_tokens": 8}, (5, 3)),
    ({"prompt_tokens": 10, "completion_tokens": 2, "input_tokens": 9,
      "prompt_tokens_details": {"cached_tokens": 4}, "total_tokens": 12}, (10, 2)),
    ({"prompt_tokens": True, "completion_tokens": 4}, (0, 4)),
    ({"prompt_tokens": 12, "completion_tokens": -2}, (12, 0)),
    ({"total_tokens": 300}, (0, 0)),
    ("unknown", (0, 0)),
])
def test_invalid_or_overlapping_usage_does_not_corrupt_translation(usage, expected):
    reply = {**response("ok"), "usage": usage}
    assert tm.parse_chat_completion(reply) == ("ok", *expected)


@pytest.mark.parametrize("price", [True, -1, "0.1", float("inf"), float("nan")])
def test_invalid_token_prices_are_rejected_before_construction(price):
    with pytest.raises(ValueError, match="prices"):
        tm.Translator("https://example.test/v1/", "", "model", output_price=price)


@pytest.mark.parametrize("profile,service_type,server_factory", [
    (PLAMO_PROFILE, gateway.PlamoService, gateway.make_server),
    (HYMT_PROFILE, hymt_gateway.HymtService, hymt_gateway.make_hymt_server),
])
def test_managed_gateway_source_override_is_request_local(local_http, profile, service_type, server_factory):
    config = GatewaySettings.from_settings({
        "asr_language": "en", "target_language": "fr",
        "subtitle_mode": {"lines": [{"type": "translation", "lang": "de", "enabled": True}]},
        "translation_prompts": {HYMT_PROFILE: "Translate {source_lang} into {target_lang}."},
    }, profile)
    backend = llama_server()
    service = service_type(backend.server_port, "model", settings=config)
    with serving(backend), serving(server_factory(0, service)) as server:
        url = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"
        t = tm.Translator(url, "", "model", prompt_profile=profile, target_language="fr")
        for source, source_text, expected_code, expected_name in (
            ("ja", "こんにちは", "ja", "日本語"),
            ("zh", "今天天氣很好", "zh-hans", "中文"),
            # Source-only codes have a separate path in the PLaMo prompt.
            ("el", "Γειά σου", "el", "Ελληνικά"),
            ("pl", "Dzień dobry", "pl", "Polski"),
            ("en", "Hello", "en", "English"),
            ("auto", "Unknown", None, None),
        ):
            for translator, target_code, target_name in (
                (t, "fr", "Français"), (t.with_target_language("de"), "de", "Deutsch"),
            ):
                assert translator.translate(source_text, source) == "Translated"
                prompt = backend.requests[-1][1]["prompt"]
                if profile == PLAMO_PROFILE:
                    input_head = plamo.TAG + "input"
                    if expected_code:
                        input_head += plamo.KEY + "lang" + plamo.VAL + expected_code
                    assert input_head + plamo.MSG + source_text in prompt
                    assert plamo.TAG + "output" + plamo.KEY + "lang" + plamo.VAL + target_code in prompt
                else:
                    instruction = f"Translate {expected_name} into {target_name}." if expected_name else f"Translate into {target_name}."
                    assert instruction in prompt
        assert service._settings.get().source_lang == "en"
        fields = {"messages": [{"role": "user", "content": "hello"}]}
        # Unknown code on a managed request is rejected, while external and
        # Flusher callers cannot override their committed source with this header.
        assert local_http.post(url, json=fields, headers={
            "X-LiveTranslate-Client": "LiveTranslate", SOURCE_LANGUAGE_HEADER: "invalid",
        }).status_code == 400
        for headers in ({SOURCE_LANGUAGE_HEADER: "ja"},
                        {SOURCE_LANGUAGE_HEADER: "ja", "X-LiveTranslate-Client": "LiveTranslate",
                         "Authorization": "Bearer flusher"}):
            assert local_http.post(url, json=fields, headers=headers).status_code == 200
            prompt = backend.requests[-1][1]["prompt"]
            assert (plamo.TAG + "input" + plamo.KEY + "lang" + plamo.VAL + "en" in prompt
                    if profile == PLAMO_PROFILE else "Translate English into Français." in prompt)

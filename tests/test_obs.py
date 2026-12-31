"""Loopback stream and desktop routing checks without OBS or native audio."""

from contextlib import closing
from http.client import HTTPConnection
import json
import socket
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from livetranslate.config.normalize import startup_values
from livetranslate.desktop import obs
from livetranslate.desktop.host import Desktop
from livetranslate.desktop.runtime import _Display


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def get(port, path, headers=None):
    with closing(HTTPConnection("127.0.0.1", port, timeout=2)) as connection:
        connection.request("GET", path, headers=headers or {})
        with connection.getresponse() as response:
            return response.status, dict(response.getheaders()), response.read()


def snapshot(stream):
    while (line := stream.readline()):
        if line.startswith(b"data: "):
            return json.loads(line[6:])
    raise AssertionError("SSE stream closed before snapshot")


def start_desktop(settings):
    desktop = Desktop()
    desktop.setup = False
    desktop.runtime = SimpleNamespace(settings=lambda: settings, start=Mock())
    desktop.dispatch("main", "ready", {})
    return desktop


def test_obs_is_an_independent_subtitle_consumer(tmp_path):
    port = free_port()
    asset = tmp_path / "background.png"
    asset.write_bytes(b"configured background bytes")
    cfg = startup_values({"crispasr_local": {"periodic_asr": False}, "subtitle_mode": {
        "enabled": False, "obs_enabled": True, "obs_port": port,
        "sentences": 2, "bg_image": str(asset),
        "lines": [{"type": "original"}, {"type": "primary_translation"},
                  {"type": "translation", "lang": "zh-hant"}],
    }})
    desktop = start_desktop(cfg)
    display = _Display(desktop.emit)
    display.configure(cfg)
    try:
        assert display.caption_targets == {"zh-hant"}
        status, headers, page = get(port, "/")
        assert status == 200 and b'/overlay.js' in page
        assert headers["Cache-Control"] == "no-store"
        assert "frame-ancestors 'none'" in headers["Content-Security-Policy"]
        assert get(port, "/overlay.js")[0] == 200
        code, headers, module = get(port, "/caption.mjs")
        assert code == 200 and headers["Content-Type"].startswith("text/javascript")
        assert b"createCaptionTimeline" in module
        assert get(port, "/events", {"Origin": "https://example.com"})[0] == 403
        assert get(port, "/", {"Host": f"example.com:{port}"})[0] == 403
        assert get(port, "/background/unknown")[0] == 404
        assert get(port, "/settings")[0] == 404

        display.update_text("一", {"": "first"}, msg_id=1)
        display.update_text("二", {"": "second"}, msg_id=2)
        display.update_text("三\n<字幕>", {"": "third", "zh-hant": "第三句"}, msg_id=3)
        with closing(HTTPConnection("127.0.0.1", port, timeout=2)) as connection:
            connection.request("GET", "/events")
            with connection.getresponse() as stream:
                assert stream.getheader("Content-Type").startswith("text/event-stream")
                state = snapshot(stream)
                assert [row["text"] for row in state["rows"]] == ["二", "三\n<字幕>"]
                assert state["rows"][-1]["translations"]["zh-hant"] == "第三句"
                assert [row["seq"] for row in state["rows"]] == [2, 3]
                assert all("revision" not in row for row in state["rows"])
                style = state["config"]
                assert style["enabled"] and "window_x" not in style
                assert style["min_display_ms_long"] == cfg["subtitle_mode"]["min_display_ms_long"]
                assert str(asset) not in json.dumps(style)
                assert get(port, style["bg_image"])[2] == asset.read_bytes()

                cfg["subtitle_mode"]["bg_color"] = "#123456"
                desktop.emit("settings", cfg)
                updated = snapshot(stream)
                assert updated["rows"] == state["rows"] and updated["age"] >= state["age"]
                assert updated["config"]["bg_color"] == "#123456"
                desktop.dispatch("main", "clear", {})
                assert snapshot(stream)["rows"] == []

                cfg["subtitle_mode"]["obs_enabled"] = False
                desktop.emit("settings", cfg)
                display.configure(cfg)
                assert display.caption_targets is None
                assert not stream.read().strip()

        cfg["subtitle_mode"]["obs_enabled"] = True
        desktop.emit("settings", cfg)
        assert get(port, "/")[0] == 200
    finally:
        desktop.obs.close()


def test_occupied_port_warns_without_stopping_desktop():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        cfg = startup_values({"subtitle_mode": {"obs_enabled": True, "obs_port": port}})
        desktop = start_desktop(cfg)
        try:
            desktop.runtime.start.assert_called_once()
            assert any(event["event"] == "warning" and str(port) in event["data"]["text"]
                       for event in desktop.out.queue)
            assert desktop.dispatch("settings", "obsStatus", {}) == {
                "requestedPort": port, "activePort": None, "url": None,
            }
            listener.close()
            result = desktop.dispatch("settings", "retryObs", {})
            assert result["requestedPort"] == result["activePort"] == port
            assert get(port, "/")[0] == 200
        finally:
            desktop.obs.close()


def test_failed_port_change_retains_listener_and_captions_until_retry():
    port = free_port()
    cfg = startup_values({"subtitle_mode": {"obs_enabled": True, "obs_port": port}})
    desktop = start_desktop(cfg)
    try:
        with socket.socket() as listener, closing(HTTPConnection("127.0.0.1", port, timeout=2)) as connection:
            listener.bind(("127.0.0.1", 0))
            listener.listen()
            wanted = listener.getsockname()[1]
            connection.request("GET", "/events")
            with connection.getresponse() as stream:
                assert snapshot(stream)["rows"] == []
                cfg["subtitle_mode"]["obs_port"] = wanted
                desktop.emit("settings", cfg)
                active_url = f"http://127.0.0.1:{port}/"
                assert desktop.dispatch("settings", "obsStatus", {}) == {
                    "requestedPort": wanted, "activePort": port, "url": active_url,
                }
                for x in range(3):
                    cfg["subtitle_mode"]["window_x"] = x
                    desktop.emit("settings", cfg)
                warnings = [item["data"]["text"] for item in desktop.out.queue if item["event"] == "warning"]
                assert len(warnings) == 1 and str(wanted) in warnings[0] and active_url in warnings[0]
                cfg["subtitle_mode"]["bg_color"] = "#112233"
                desktop.emit("settings", cfg)
                assert snapshot(stream)["config"]["bg_color"] == "#112233"
                desktop.emit("subtitle", {"id": 1, "text": "still serving", "translations": {}})
                rows = snapshot(stream)["rows"]
                assert rows[0]["text"] == "still serving"
                listener.close()
                status = desktop.dispatch("settings", "retryObs", {})
                assert status["activePort"] == wanted and status["url"] == f"http://127.0.0.1:{wanted}/"
                assert not stream.read().strip()
        with closing(HTTPConnection("127.0.0.1", wanted, timeout=2)) as connection:
            connection.request("GET", "/events")
            with connection.getresponse() as stream:
                assert snapshot(stream)["rows"] == rows
        with pytest.raises(OSError):
            get(port, "/")
    finally:
        desktop.obs.close()


def test_candidate_thread_failure_releases_new_port_and_keeps_old_service(monkeypatch):
    previous = free_port()
    cfg = startup_values({"subtitle_mode": {"obs_enabled": True, "obs_port": previous}})
    desktop = start_desktop(cfg)
    try:
        cfg["subtitle_mode"]["obs_port"] = wanted = free_port()
        with monkeypatch.context() as stub:
            stub.setattr(obs._Server, "start", Mock(side_effect=RuntimeError("start failed")))
            desktop.emit("settings", cfg)
            assert get(previous, "/")[0] == 200
        desktop.obs.configure(cfg)
        assert get(wanted, "/")[0] == 200
    finally:
        desktop.obs.close()


def test_obs_publishes_complete_rows_and_ignores_duplicate_or_old_ids():
    port = free_port()
    cfg = startup_values({"crispasr_local": {"periodic_asr": False}, "subtitle_mode": {
        "enabled": True, "obs_enabled": True, "obs_port": port, "sentences": 2,
    }})
    desktop = start_desktop(cfg)
    display = _Display(desktop.emit)
    display.configure(cfg)
    try:
        with closing(HTTPConnection("127.0.0.1", port, timeout=2)) as connection:
            connection.request("GET", "/events")
            with connection.getresponse() as stream:
                initial = snapshot(stream)
                assert initial["rows"] == []
                display.update_text("第一句", {"": "[error: timeout]"}, msg_id=1)
                first, = snapshot(stream)["rows"]
                display.update_text("第二句", {"": "Two.", "en": "Two."}, msg_id=2)
                rows = snapshot(stream)["rows"]
                assert rows[0] == first and rows[1]["seq"] > first["seq"]
                assert rows[1]["translations"] == {"": "Two.", "en": "Two."}
                assert "update" not in rows[1]
                revision = desktop.obs._revision
                display.update_text("old", {"": "stale"}, msg_id=1)
                display.update_text("duplicate", {"": "stale"}, msg_id=2)
                assert desktop.obs._revision == revision
                assert desktop.dispatch("subtitle", "subtitleState", {})["last"]["text"] == "第二句"
                cfg["subtitle_mode"]["sentences"] = 2
                cfg["crispasr_local"]["periodic_asr"] = True
                desktop.emit("settings", cfg)
                state = snapshot(stream)
                assert state["config"]["sentences"] == 1 and state["rows"] == [rows[1]]
                desktop.emit("clear", {})
                cleared = snapshot(stream)
                assert cleared["rows"] == []
                assert cleared["generation"] > initial["generation"]
                display.update_text("第三句", {"": "Three."}, msg_id=3)
                state = snapshot(stream)
                assert [r["id"] for r in state["rows"]] == [3]
                assert state["generation"] == cleared["generation"]
    finally:
        desktop.obs.close()


def test_clear_discards_pending_captions_on_both_outputs():
    port = free_port()
    cfg = startup_values({"subtitle_mode": {"enabled": True, "obs_enabled": True, "obs_port": port}})
    desktop = start_desktop(cfg)
    display = _Display(desktop.emit)
    display.configure(cfg)
    try:
        display.add_message(1, "", "first", "en", 0)
        display.add_message(2, "", "second", "en", 0)
        desktop.dispatch("main", "clear", {})
        display.update_text("first", {"": "第一句"}, msg_id=1)
        display.update_text("second", {"": "[error: timeout]"}, msg_id=2)
        assert desktop.dispatch("subtitle", "subtitleState", {})["last"] is None
        assert all(msg.get("event") != "subtitle" for msg in desktop.out.queue)
        with closing(HTTPConnection("127.0.0.1", port, timeout=2)) as connection:
            connection.request("GET", "/events")
            with connection.getresponse() as stream:
                assert snapshot(stream)["rows"] == []
                display.add_message(3, "", "third", "en", 0)
                display.update_text("third", {"": "第三句"}, msg_id=3)
                row, = snapshot(stream)["rows"]
                assert row["text"] == "third" and row["translations"] == {"": "第三句"}
                assert desktop.dispatch("subtitle", "subtitleState", {})["last"]["id"] == 3
    finally:
        desktop.obs.close()

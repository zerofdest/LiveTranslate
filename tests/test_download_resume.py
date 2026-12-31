"""Exercise actual HTTP range handling with small in-memory responses."""
from contextlib import nullcontext
import hashlib
import io
import zipfile
from dataclasses import replace
from threading import Event
from unittest.mock import Mock, patch

import httpx
import pytest

from livetranslate.assets import CRISPASR_PACKAGES, ASR_MODELS, ASR_DEFAULT
from livetranslate.translation.local.downloads import (
    download_model, partial_path, DownloadCancelled, prepare_download, install_prepared,
)

DATA = b"x" * (1024 * 1024) + b"last bytes"
MODEL = replace(ASR_MODELS[ASR_DEFAULT], sha256=hashlib.sha256(DATA).hexdigest())


def response(code, data, **headers):
    return nullcontext(httpx.Response(code, content=data, headers=headers, request=httpx.Request("GET", MODEL.url)))


def fetch(folder):
    download_model(MODEL, folder, Event(), Mock())


def test_cancel_resume_then_skip(tmp_path):
    cancel = Event()
    with patch("httpx.stream", return_value=response(200, DATA)), pytest.raises(DownloadCancelled):
        download_model(MODEL, tmp_path, cancel, lambda pct: cancel.set() if pct else None)
    part = partial_path(MODEL, tmp_path)
    offset = part.stat().st_size
    assert offset == 1024 * 1024
    headers = {"Content-Range": f"bytes {offset}-{len(DATA)-1}/{len(DATA)}"}
    with patch("httpx.stream", return_value=response(206, DATA[offset:], **headers)) as http:
        fetch(tmp_path)
        fetch(tmp_path)
        assert http.call_count == 1
        assert http.call_args.kwargs["headers"]["Range"] == f"bytes={offset}-"
    assert (tmp_path / MODEL.filename).read_bytes() == DATA
    assert not part.exists()


@pytest.mark.parametrize("status", [200, 416, 206])
def test_range_unavailable_or_wrong_start(tmp_path, status):
    partial_path(MODEL, tmp_path).write_bytes(DATA[:12])
    replies = [response(200, DATA)]
    if status != 200:
        replies.insert(0, response(status, b"bad", **{"Content-Range": "bytes 0-2/3"}))
    with patch("httpx.stream", side_effect=replies) as http:
        fetch(tmp_path)
        assert http.call_count == len(replies)
        if status != 200:
            assert "Range" not in http.call_args.kwargs["headers"]
    assert (tmp_path / MODEL.filename).read_bytes() == DATA


def test_bad_partial_never_published(tmp_path):
    part = partial_path(MODEL, tmp_path)
    part.write_bytes(b"bad")
    headers = {"Content-Range": f"bytes 3-{len(DATA)-1}/{len(DATA)}"}
    with patch("httpx.stream", return_value=response(206, DATA[3:], **headers)), pytest.raises(ValueError, match="SHA-256"):
        fetch(tmp_path)
    assert not part.exists()
    assert not (tmp_path / MODEL.filename).exists()


def test_setup_cache_reuses_zip_and_repairs_missing_dll(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        archive.writestr("bin/crispasr.exe", b"exe")
        archive.writestr("bin/test.dll", b"dll")
    payload = buf.getvalue()
    asset = replace(CRISPASR_PACKAGES[0], sha256=hashlib.sha256(payload).hexdigest())
    def install_cached(*, keep_archive):
        cancel = Event()
        retry = partial_path(asset, tmp_path).is_file()
        prepare_download(asset, tmp_path, cancel, Mock())
        install_prepared((asset,), tmp_path, cancel, Mock(), keep_archive=keep_archive, retry=retry)

    with patch("httpx.stream", return_value=response(200, payload)) as http:
        install_cached(keep_archive=True)
        with patch("livetranslate.translation.local.downloads._install_runtime") as install:
            install_cached(keep_archive=True)
            install.assert_not_called()
        (tmp_path / "test.dll").unlink()
        install_cached(keep_archive=False)
        assert (tmp_path / "test.dll").read_bytes() == b"dll"
        assert not partial_path(asset, tmp_path).exists()
        http.assert_called_once()

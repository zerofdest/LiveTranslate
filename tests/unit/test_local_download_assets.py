"""Local engine assets: verified archives and checksum rejection."""
import hashlib
import io
import zipfile
from dataclasses import replace
from threading import Event
from unittest.mock import Mock, patch

import pytest

from livetranslate.asr.local_settings import CRISPASR_PACKAGES
from livetranslate.translation.local.catalog import LLAMA_PACKAGES
from livetranslate.translation.local.downloads import download_asset


def download(payload, asset, directory):
    response = Mock(status_code=200, headers={"Content-Length": str(len(payload))})
    response.iter_bytes.return_value = iter([payload])
    context = Mock()
    context.__enter__ = Mock(return_value=response)
    context.__exit__ = Mock(return_value=False)
    with patch("livetranslate.translation.local.downloads.httpx.stream", return_value=context):
        download_asset(asset, directory, Event(), Mock(), Mock())


@pytest.mark.parametrize("asset", [CRISPASR_PACKAGES[0], LLAMA_PACKAGES[0]])
def test_verified_zip_installs_engine_and_dll(tmp_path, asset):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as z:
        z.writestr("runtime/" + asset.runtime_executable, b"new executable")
        z.writestr("runtime/ggml.dll", b"new dll")
    payload = data.getvalue()
    asset = replace(asset, sha256=hashlib.sha256(payload).hexdigest())
    (tmp_path / asset.runtime_executable).write_bytes(b"old executable")
    download(payload, asset, tmp_path)
    assert (tmp_path / asset.runtime_executable).read_bytes() == b"new executable"
    assert (tmp_path / "ggml.dll").read_bytes() == b"new dll"
    assert not (tmp_path / asset.filename).exists()


def test_invalid_archive_checksum_preserves_existing_runtime(tmp_path):
    asset = CRISPASR_PACKAGES[0]
    exe = tmp_path / asset.runtime_executable
    exe.write_bytes(b"existing executable")
    with pytest.raises(ValueError, match="checksum mismatch"):
        download(b"tampered", asset, tmp_path)
    assert exe.read_bytes() == b"existing executable"
    assert not (tmp_path / asset.filename).exists()

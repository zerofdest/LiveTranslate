"""Pinned downloads used by the local translation settings."""

import hashlib
import shutil
import tempfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import httpx


LLAMA_RELEASE_URL = "https://github.com/ggml-org/llama.cpp/releases/tag/b13141"
LLAMA_EXECUTABLE = "llama.exe"
MIN_LLAMA_BUILD = 12977


@dataclass(frozen=True)
class Asset:
    filename: str
    url: str
    size: str = ""
    sha256: str = ""


LLAMA_PACKAGES = tuple(
    Asset(
        f"llama-b13141-bin-win-{variant}.zip",
        f"https://github.com/ggml-org/llama.cpp/releases/download/b13141/llama-b13141-bin-win-{variant}.zip",
        size,
        sha256,
    )
    for variant, size, sha256 in (
        ("cpu-arm64", "13 MB", "4e23cef0671dcda65c2e644d217e71791779748b2e5f548911d1c91d619fd170"),
        ("cpu-x64", "24.5 MB", "600e725a3e7747e35ad229c88af004a0daab6c3b0f3cfc5de0ae245a75f089fc"),
        ("cuda-12.4-x64", "360 MB", "d86be9e222ca81682d3a0f7b82263ed04a65d60cba4e4e46ecb647c87549db03"),
        ("cuda-13.5-arm64", "213 MB", "16fee5eb7d66f4b6438b4dc9951b91cd5f98baf06a25156591d4c837656ceeab"),
        ("cuda-13.5-x64", "225 MB", "10bc06e1197476b8249ca1ed5483b237240a76f728fe1ad01534c6d1721e3357"),
        ("opencl-adreno-arm64", "14.1 MB", "5ba36e963f786c05881d03687fba74ce239b8cfa227473f162a4d956b4c45144"),
        ("openvino-2026.5-x64", "103 MB", "6bbf5395f1835f603025b89145d949022b1feeb5814d26b6eedc695bef3e383f"),
        ("rocm-10.0-x64", "301 MB", "cf890b58537cccd7d35f8083d47ab73bb2355285b91e12bf792f40afeb215c58"),
        ("sycl-x64", "168 MB", "bb685220c2b343b33df0b4d7271c615d9afb4021970f39a0e44e003cf4e448c0"),
        ("vulkan-arm64", "25.1 MB", "919568bdb9b19b0c6ea36404017f2344900517dcf1d3f28709fdc2cd6adebfd8"),
        ("vulkan-x64", "37 MB", "eb8bf92ec3184e45c6c7ec9f3f23127cdf8bafb690f16de1aec151269d39891b"),
    )
)

PLAMO_MODEL = "plamo-3-translate-2b-Q4_K_M.gguf"
PLAMO_08B_MODEL = "plamo-3-translate-0.8b-Q4_K_M.gguf"
PLAMO_8B_MODEL = "plamo-3-translate-8b-Q4_K_M.gguf"
PLAMO_MODELS = frozenset((PLAMO_MODEL, PLAMO_08B_MODEL, PLAMO_8B_MODEL))
HYMT_18B_MODELS = ("Hy-MT3-1.8B-Q8_0.gguf", "Hy-MT3-1.8B-Q4_K_M.gguf")
HYMT_7B_MODELS = ("Hy-MT3-7B-Q8_0.gguf", "Hy-MT3-7B-Q4_K_M.gguf")
MODEL_ASSETS = {
    filename: Asset(filename, f"https://huggingface.co/{repo}/resolve/main/{filename}?download=true")
    for filename, repo in (
        (PLAMO_MODEL, "pfnet/plamo-3-translate-2b-GGUF"),
        (PLAMO_08B_MODEL, "pfnet/plamo-3-translate-0.8b-GGUF"),
        (PLAMO_8B_MODEL, "pfnet/plamo-3-translate-8b-GGUF"),
        *((model, "tencent/Hy-MT3-1.8B-GGUF") for model in HYMT_18B_MODELS),
        *((model, "tencent/Hy-MT3-7B-GGUF") for model in HYMT_7B_MODELS),
    )
}


class DownloadCancelled(Exception):
    pass


class _RollbackError(OSError):
    pass


def _check_cancelled(cancelled):
    if cancelled.is_set():
        raise DownloadCancelled


def _install_runtime(archive_path, work_dir, destination, cancelled):
    extracted = work_dir / "extracted"
    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            _check_cancelled(cancelled)
            name = PurePosixPath(member.filename)
            if name.is_absolute() or ".." in name.parts or "\\" in member.filename or ":" in member.filename:
                raise ValueError(f"Invalid ZIP path: {member.filename}")
            archive.extract(member, extracted)

    executables = list(extracted.rglob(LLAMA_EXECUTABLE))
    if len(executables) != 1 or not executables[0].is_file():
        raise ValueError(f"Expected one {LLAMA_EXECUTABLE} in the ZIP")
    package_dir = executables[0].parent
    files = [path for path in package_dir.rglob("*") if path.is_file()]
    files.sort(key=lambda path: path == executables[0])

    _check_cancelled(cancelled)
    replaced = []
    try:
        for source in files:
            relative = source.relative_to(package_dir)
            target = destination / relative
            if not target.resolve().is_relative_to(destination):
                raise ValueError(f"Invalid installation path: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            backup = None
            if target.exists():
                if not target.is_file():
                    raise OSError(f"Expected a regular file: {target}")
                backup = work_dir / "backup" / relative
                backup.parent.mkdir(parents=True, exist_ok=True)
                target.replace(backup)
            replaced.append((target, backup))
            source.replace(target)
    except (OSError, ValueError):
        rollback_error = None
        for target, backup in reversed(replaced):
            try:
                if backup is None:
                    target.unlink(missing_ok=True)
                else:
                    backup.replace(target)
            except OSError as error:
                rollback_error = error
        if rollback_error:
            raise _RollbackError(f"Could not restore all files. Backups: {work_dir / 'backup'}") from rollback_error
        raise


def download_asset(asset, directory, cancelled, progress, installing):
    """Stage an asset beside its destination and publish it after validation."""
    _check_cancelled(cancelled)
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(prefix=".livetranslate-download-", dir=directory))
    keep_backups = False
    try:
        staged = work_dir / asset.filename
        digest = hashlib.sha256() if asset.sha256 else None
        with httpx.stream(
            "GET", asset.url, follow_redirects=True, timeout=20.0, headers={"Accept-Encoding": "identity"}
        ) as response, staged.open("wb") as output:
            response.raise_for_status()
            if response.status_code != 200:
                raise ValueError(f"Expected a complete download, got HTTP {response.status_code}")
            total = int(response.headers.get("Content-Length") or 0)
            downloaded = 0
            progress(0 if total else -1)
            for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                _check_cancelled(cancelled)
                output.write(chunk)
                if digest is not None:
                    digest.update(chunk)
                downloaded += len(chunk)
                if total:
                    progress(min(100, downloaded * 100 // total))
            if total and response.headers.get("Content-Encoding", "identity") == "identity" and downloaded != total:
                raise ValueError(f"Incomplete download: {downloaded} of {total} bytes")
        _check_cancelled(cancelled)

        if digest is not None:
            if digest.hexdigest() != asset.sha256:
                raise ValueError("SHA-256 checksum mismatch")
            installing()
            _install_runtime(staged, work_dir, directory, cancelled)
        else:
            with staged.open("rb") as model:
                if len(header := model.read(24)) != 24 or header[:4] != b"GGUF":
                    raise ValueError("The download does not have a valid GGUF header")
            staged.replace(directory / asset.filename)
    except _RollbackError:
        keep_backups = True
        raise
    finally:
        if not keep_backups:
            shutil.rmtree(work_dir, ignore_errors=True)

"""Pinned downloads and installation shared by local engines."""

import hashlib
import shutil
import stat
import tempfile
import threading
import zipfile
from pathlib import Path, PurePosixPath


class DownloadCancelled(Exception):
    pass


class _RollbackError(OSError):
    pass


def _check_cancelled(cancelled):
    if cancelled.is_set():
        raise DownloadCancelled


# The settings panel and confirmation can probe the same multi-GB file.
# Keep at most one successful verification per catalog filename in memory.
_verified = {}
_model_locks = {}
_guard = threading.Lock()


def _identity(path):
    info = path.stat()
    if not stat.S_ISREG(info.st_mode):
        raise OSError(f"Expected a regular file: {path}")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def verify_model(asset, path, cancelled=None):
    """Check an installed model. Never cache an error or an incomplete read."""
    # Concurrent panel and Confirm probes share one read per model.
    with _guard:
        lock = _model_locks.setdefault(asset.filename, threading.Lock())
    with lock:
        return _verify_file(asset, path, cancelled)


def _verify_file(asset, path, cancelled):
    try:
        identity = _identity(path)
        stamp = (path, asset.sha256, identity)
        if _verified.get(asset.filename) == stamp:
            return True
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                if cancelled and cancelled():
                    return False
                digest.update(chunk)
        if digest.hexdigest() != asset.sha256 or _identity(path) != identity:
            return False
    except OSError:
        return False
    _verified[asset.filename] = stamp
    return True


def _install_runtime(archive_path, work_dir, destination, cancelled, executable_name):
    extracted = work_dir / "extracted"
    with zipfile.ZipFile(archive_path) as archive:
        for member in archive.infolist():
            _check_cancelled(cancelled)
            name = PurePosixPath(member.filename)
            if name.is_absolute() or ".." in name.parts or "\\" in member.filename or ":" in member.filename:
                raise ValueError(f"Invalid ZIP path: {member.filename}")
            archive.extract(member, extracted)

    executables = list(extracted.rglob(executable_name))
    if len(executables) != 1 or not executables[0].is_file():
        raise ValueError(f"Expected one {executable_name} in the ZIP")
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
    import httpx

    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(prefix=".livetranslate-download-", dir=directory))
    keep_backups = False
    try:
        staged = work_dir / asset.filename
        digest = hashlib.sha256()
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
                digest.update(chunk)
                downloaded += len(chunk)
                if total:
                    progress(min(100, downloaded * 100 // total))
            if total and response.headers.get("Content-Encoding", "identity") == "identity" and downloaded != total:
                raise ValueError(f"Incomplete download: {downloaded} of {total} bytes")
        _check_cancelled(cancelled)

        if digest.hexdigest() != asset.sha256:
            raise ValueError(f"SHA-256 checksum mismatch: {asset.filename}")
        if asset.runtime_executable:
            installing()
            _install_runtime(staged, work_dir, directory, cancelled, asset.runtime_executable)
        else:
            staged.replace(directory / asset.filename)
    except _RollbackError:
        keep_backups = True
        raise
    finally:
        if not keep_backups:
            shutil.rmtree(work_dir, ignore_errors=True)

"""Pinned downloads and installation shared by local engines."""

import hashlib
import re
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


def partial_path(asset, directory):
    return Path(directory) / f".livetranslate-{asset.sha256}.part"


def _fetch(asset, staged, cancelled, progress):
    """Resume only at an exact byte boundary. The catalog digest covers both parts."""
    import httpx

    digest = hashlib.sha256()
    offset = 0
    if staged.exists() or staged.is_symlink():
        if staged.is_symlink() or not staged.is_file() or staged.stat().st_nlink != 1:
            raise ValueError(f"Invalid partial download: {staged}")
        with staged.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                _check_cancelled(cancelled)
                digest.update(chunk)
                offset += len(chunk)
        if digest.hexdigest() == asset.sha256:
            progress(100)
            return

    while True:
        headers = {"Accept-Encoding": "identity"}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        _check_cancelled(cancelled)
        with httpx.stream("GET", asset.url, follow_redirects=True, timeout=20.0, headers=headers) as response:
            status = response.status_code
            if offset and status == 416:
                # A complete file would already have passed the digest check.
                staged.unlink()
                offset = 0
                continue
            response.raise_for_status()
            if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise ValueError("Expected an uncompressed download")
            length = int(response.headers.get("Content-Length") or 0)
            if status == 200:
                # Range ignored. Never append a full response to a partial file.
                offset = 0
                digest = hashlib.sha256()
                total = length
                staged.unlink(missing_ok=True)
            elif status == 206 and offset:
                match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", response.headers.get("Content-Range", ""))
                start, end, total = map(int, match.groups()) if match else (-1, -1, -1)
                if start != offset or end != total - 1 or end < start or (length and length != total - offset):
                    staged.unlink()
                    offset = 0
                    continue
            else:
                raise ValueError(f"Unexpected download status: HTTP {status}")
            progress(offset * 100 // total if total else -1)
            with staged.open("ab" if offset else "xb") as output:
                for chunk in response.iter_bytes(chunk_size=1024 * 1024):
                    _check_cancelled(cancelled)
                    output.write(chunk)
                    digest.update(chunk)
                    offset += len(chunk)
                    if total:
                        progress(min(100, offset * 100 // total))
            if total and offset != total:
                if offset > total:
                    staged.unlink()
                raise ValueError(f"Incomplete download: {offset} of {total} bytes")
            break
    if digest.hexdigest() != asset.sha256:
        staged.unlink()
        raise ValueError(f"SHA-256 checksum mismatch: {asset.filename}")


def _already_installed(archive_path, directory, executable, cancelled):
    """On setup retry compare all installed files to the verified runtime ZIP."""
    with zipfile.ZipFile(archive_path) as archive:
        entries = [(PurePosixPath(m.filename), m) for m in archive.infolist() if not m.is_dir()]
        roots = [path.parent for path, _ in entries if path.name == executable]
        if len(roots) != 1:
            return False
        for path, member in entries:
            if not path.is_relative_to(roots[0]):
                continue
            target = directory / path.relative_to(roots[0])
            if not target.resolve().is_relative_to(directory) or not target.is_file():
                return False
            if target.stat().st_size != member.file_size:
                return False
            with archive.open(member) as source, target.open("rb") as current:
                while chunk := source.read(1024 * 1024):
                    _check_cancelled(cancelled)
                    if current.read(len(chunk)) != chunk:
                        return False
    return True


def download_asset(asset, directory, cancelled, progress, installing, *, keep_archive=False):
    """Keep interrupted transfers and verified setup ZIPs beside their destination."""
    _check_cancelled(cancelled)
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / asset.filename
    if not asset.runtime_executable and verify_model(asset, target, cancelled.is_set):
        progress(100)
        return
    staged = partial_path(asset, directory)
    retry = staged.is_file()
    _fetch(asset, staged, cancelled, progress)
    _check_cancelled(cancelled)
    if not asset.runtime_executable:
        staged.replace(target)
        return

    if not (retry and _already_installed(staged, directory, asset.runtime_executable, cancelled)):
        installing()
        work_dir = Path(tempfile.mkdtemp(prefix=".livetranslate-download-", dir=directory))
        keep_backups = False
        try:
            _install_runtime(staged, work_dir, directory, cancelled, asset.runtime_executable)
        except _RollbackError:
            keep_backups = True
            raise
        finally:
            if not keep_backups:
                shutil.rmtree(work_dir, ignore_errors=True)
    if not keep_archive:
        staged.unlink()

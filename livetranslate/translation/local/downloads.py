"""Pinned downloads and installation shared by local engines."""

from contextlib import contextmanager
import hashlib
import io
import re
import shutil
import stat
import tempfile
import threading
import zipfile
import tarfile

from livetranslate.assets import CRISPASR_TAG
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


RECEIPT = ".livetranslate-crispasr-version"


def library_receipt(directory):
    """Library archives have no CLI. Bind the installed release to the DLL bytes."""
    try:
        tag, expected, variant = (directory / RECEIPT).read_text("ascii").split()
        if not re.fullmatch(r"v[0-9]+[.][0-9]+[.][0-9]+", tag):
            return None
        with (directory / "crispasr.dll").open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == expected:
                return tuple(map(int, tag[1:].split("."))), variant
    except (OSError, UnicodeError, ValueError):
        pass
    return None


def _safe_member(filename):
    name = PurePosixPath(filename)
    if name.is_absolute() or ".." in name.parts or "\\" in filename or ":" in filename:
        raise ValueError(f"Invalid archive path: {filename}")
    if any(part.endswith((" ", ".")) or re.fullmatch(
            r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:[.].*)?", part, re.I)
           for part in name.parts):
        raise ValueError(f"Invalid Windows archive path: {filename}")
    return name


def _copy(source, target, cancelled):
    while chunk := source.read(1024 * 1024):
        _check_cancelled(cancelled)
        target.write(chunk)


@contextmanager
def _replace_files(destination, backup_dir, cancelled):
    """Write directly to the engine directory, retaining only original files for rollback."""
    replaced = []

    def preserve(target, backup):
        if target.is_symlink() or not target.resolve().is_relative_to(destination):
            raise ValueError(f"Invalid installation path: {target}")
        if target.exists():
            if not target.is_file() or target.stat().st_nlink != 1:
                raise OSError(f"Expected a regular, unlinked file: {target}")
            backup.parent.mkdir(parents=True, exist_ok=True)
            target.replace(backup)
        else:
            backup = None
        replaced.append((target, backup))

    def write(relative, source):
        _check_cancelled(cancelled)
        target = destination / relative
        if not target.resolve().is_relative_to(destination):
            raise ValueError(f"Invalid installation path: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        preserve(target, backup_dir / relative)
        with target.open("xb") as output:
            _copy(source, output, cancelled)

    def disable_stale_cuda():
        for stale in destination.glob("ggml-cuda*.dll"):
            if stale.is_file() and not stale.is_symlink():
                backup = stale.with_name(stale.name + "." + backup_dir.name + ".disabled")
                preserve(stale, backup)

    try:
        yield write, disable_stale_cuda
        _check_cancelled(cancelled)
    except BaseException:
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
            raise _RollbackError(f"Could not restore all files. Backups: {backup_dir}") from rollback_error
        raise


def _unique_paths(paths):
    seen = set()
    for path in paths:
        key = str(path).casefold()
        if key in seen:
            raise ValueError(f"Duplicate archive path: {path}")
        seen.add(key)


def _zip_entries(archive, executable_name):
    entries = []
    for member in archive.infolist():
        name = _safe_member(member.filename)
        if stat.S_ISLNK(member.external_attr >> 16):
            raise ValueError(f"Invalid ZIP member: {name}")
        if not member.is_dir():
            entries.append((name, member))
    roots = [path.parent for path, _ in entries if path.name == executable_name]
    if len(roots) != 1:
        raise ValueError(f"Expected one {executable_name} in the archive")
    entries = [(path.relative_to(roots[0]), m) for path, m in entries if path.is_relative_to(roots[0])]
    if executable_name.startswith("cudart64_"):
        suffix = executable_name.removeprefix("cudart")
        names = {PurePosixPath(stem + suffix) for stem in ("cublas", "cublasLt", "cudart")}
        entries = [(path, m) for path, m in entries if path in names]
        if {path for path, _ in entries} != names:
            raise ValueError("Incomplete CUDA runtime")
    _unique_paths(path for path, _ in entries)
    entries.sort(key=lambda item: item[0].name == executable_name)
    return entries


def _install_runtime(archive_path, backup_dir, destination, cancelled, executable_name):
    """Flatten the published runtime layout while streaming each entry directly to its destination."""
    with _replace_files(destination, backup_dir, cancelled) as (write, disable_stale_cuda):
        if executable_name == "crispasr.dll":
            # Scan just the main bin/ DLLs, ignoring the SDK's duplicate ggml/bin/.
            with tarfile.open(archive_path, "r:gz") as archive:
                entries = []
                variant = "default"
                for member in archive:
                    _check_cancelled(cancelled)
                    name = _safe_member(member.name)
                    if member.isdir():
                        continue
                    if not member.isfile():
                        raise ValueError(f"Invalid archive member: {name}")
                    if name.parts[-2:-1] != ("bin",) or len(name.parts) > 3 or name.suffix.lower() != ".dll":
                        continue
                    if name.name == "crispasr.dll" and "cuda126" in name.parts[0]:
                        variant = "cuda126"
                    entries.append((PurePosixPath(name.name), member))
                _unique_paths(path for path, _ in entries)
                names = {path.name for path, _ in entries}
                from livetranslate.asr.native import REQUIRED_DLLS
                missing = set(REQUIRED_DLLS) - names
                if missing:
                    raise ValueError("Incomplete CrispASR library: " + ", ".join(sorted(missing)))
                if not any(name.startswith("ggml-cuda") for name in names):
                    disable_stale_cuda()
                for path, member in entries:
                    with archive.extractfile(member) as source:
                        write(path, source)
            with (destination / "crispasr.dll").open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            write(PurePosixPath(RECEIPT), io.BytesIO(f"{CRISPASR_TAG} {digest} {variant}".encode("ascii")))
        else:
            with zipfile.ZipFile(archive_path) as archive:
                entries = _zip_entries(archive, executable_name)
                names = {path.name for path, _ in entries}
                if "ggml.dll" in names and not any(name.startswith("ggml-cuda") for name in names):
                    disable_stale_cuda()
                for path, member in entries:
                    with archive.open(member) as source:
                        write(path, source)


def _with_backups(directory, install):
    backup_dir = Path(tempfile.mkdtemp(prefix=".livetranslate-backup-", dir=directory))
    keep = False
    try:
        install(backup_dir)
    except _RollbackError:
        keep = True
        raise
    finally:
        if not keep:
            shutil.rmtree(backup_dir, ignore_errors=True)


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
        for path, member in _zip_entries(archive, executable):
            target = directory / path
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


def prepare_download(asset, directory, cancelled, progress):
    """Download to the selected engine directory. DLLs are never overwritten before verification."""
    directory.mkdir(parents=True, exist_ok=True)
    staged = partial_path(asset, directory)
    _fetch(asset, staged, cancelled, progress)
    _check_cancelled(cancelled)
    return staged


def stage_local_files(paths, allowed, directory, cancelled, progress):
    """Match locally supplied bytes to the pinned catalog, then stage in the target folder."""
    directory.mkdir(parents=True, exist_ok=True)
    if not paths or len(paths) > len(allowed):
        raise ValueError("Select one supported archive or CUDA DLLs.")
    by_hash = {a.sha256: a for a in allowed}
    found = {}
    for i, path in enumerate(paths, 1):
        _check_cancelled(cancelled)
        path = Path(path).resolve(strict=True)
        if not path.is_file():
            raise ValueError(f"Expected a file: {path}")
        progress(f"{i}/{len(paths)} · {path.name}", -1)
        # Do not trust a filename, and do not remove the user's source archive.
        with path.open("rb") as source:
            digest = hashlib.sha256()
            while chunk := source.read(1024 * 1024):
                _check_cancelled(cancelled)
                digest.update(chunk)
            asset = by_hash.get(digest.hexdigest())
            if asset is None:
                raise ValueError(f"SHA-256 does not match a supported package: {path.name}")
            if asset.filename in found:
                raise ValueError(f"Duplicate package: {asset.filename}")
            staged = partial_path(asset, directory)
            if path != staged:
                # Overwrite only our partial file, never an arbitrary linked file.
                if staged.is_symlink() or (staged.exists() and not staged.is_file()):
                    raise ValueError(f"Invalid partial download: {staged}")
                staged.unlink(missing_ok=True)
                source.seek(0)
                with staged.open("xb") as output:
                    _copy(source, output, cancelled)
            if not verify_model(asset, staged, cancelled.is_set):
                _check_cancelled(cancelled)
                raise ValueError(f"SHA-256 mismatch after copying: {path.name}")
            found[asset.filename] = asset
        progress(f"{i}/{len(paths)} · {path.name}", 100)
    return tuple(found.values())


def install_prepared(assets, directory, cancelled, installing, *, keep_archive=False, retry=False):
    """Install verified staged bytes. A batch of standalone CUDA DLLs rolls back together."""
    _check_cancelled(cancelled)
    for asset in assets:
        staged = partial_path(asset, directory)
        if staged.is_symlink() or not verify_model(asset, staged, cancelled.is_set):
            _check_cancelled(cancelled)
            raise ValueError(f"SHA-256 checksum mismatch: {asset.filename}")
    _check_cancelled(cancelled)
    installing()
    if len(assets) == 1 and assets[0].runtime_executable:
        asset = assets[0]
        staged = partial_path(asset, directory)
        if not (retry and not asset.filename.endswith(".tar.gz") and
                _already_installed(staged, directory, asset.runtime_executable, cancelled)):
            _with_backups(directory, lambda backups: _install_runtime(
                staged, backups, directory, cancelled, asset.runtime_executable))
    else:
        if not all(asset.filename.lower().endswith(".dll") and not asset.runtime_executable for asset in assets):
            raise ValueError("Select a single archive or compatible CUDA DLLs")
        def publish(backups):
            with _replace_files(directory, backups, cancelled) as (write, _):
                for asset in assets:
                    with partial_path(asset, directory).open("rb") as source:
                        write(PurePosixPath(asset.filename), source)
        _with_backups(directory, publish)
    if not keep_archive:
        for asset in assets:
            partial_path(asset, directory).unlink(missing_ok=True)


def download_asset(asset, directory, cancelled, progress, installing, *, keep_archive=False):
    """Models and Quick Setup keep the existing resumable download contract."""
    _check_cancelled(cancelled)
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / asset.filename
    if not asset.runtime_executable and verify_model(asset, target, cancelled.is_set):
        progress(100)
        return
    staged = partial_path(asset, directory)
    retry = staged.is_file()
    prepare_download(asset, directory, cancelled, progress)
    if not asset.runtime_executable:
        if target.is_symlink():
            raise ValueError(f"Invalid installation path: {target}")
        staged.replace(target)
        return
    install_prepared((asset,), directory, cancelled, installing,
                     keep_archive=keep_archive, retry=retry)

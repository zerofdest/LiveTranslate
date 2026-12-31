"""Quick Setup discovery and bounded transfers under the desktop download lock."""
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
import os
from pathlib import Path
from threading import Lock

from livetranslate.asr.local_settings import CRISPASR_SETTINGS
from livetranslate.assets import CRISPASR_EXECUTABLE, LLAMA_EXECUTABLE
from livetranslate.i18n import t
from livetranslate.translation.local.config import LOCAL_BACKEND, LLAMA_SERVER_EXECUTABLE
from livetranslate.translation.local.downloads import (
    DownloadCancelled, download_asset, install_prepared, partial_path, prepare_download,
)


def _candidates(group, default):
    """Prefer portable installs. Never interpret an empty or relative PATH entry as CWD."""
    variables = ("CRISPASR_PATH",) if group == "crispasr" else ("LLAMA_CPP_PATH", "LLAMA_PATH")
    files = ((CRISPASR_EXECUTABLE, "crispasr.dll") if group == "crispasr"
             else (LLAMA_EXECUTABLE, LLAMA_SERVER_EXECUTABLE))
    values = [os.environ.get(key, "") for key in variables]
    values.extend(os.environ.get("PATH", "").split(os.pathsep))
    seen = set()
    for raw in [str(default), *values]:
        folder = Path(os.path.expandvars(raw.strip().strip('"')))
        if not folder.is_absolute():
            continue
        try:
            if folder.name.lower() in files and folder.is_file():
                folder = folder.parent
            folder = folder.resolve(strict=True)
            if folder in seen or not folder.is_dir():
                continue
            seen.add(folder)
            if group == "crispasr":
                if not (folder / "crispasr.dll").is_file():
                    continue
            elif not all((folder / name).is_file() for name in files):
                continue
        except (OSError, RuntimeError, ValueError):
            continue
        yield folder


def _find(group, default, cuda, cancelled, probe):
    for folder in _candidates(group, default):
        if cancelled.is_set():
            raise DownloadCancelled
        try:
            if cuda:
                if not any(path.is_file() for path in folder.glob("ggml-cuda*.dll")):
                    continue
            elif not (folder / "ggml-vulkan.dll").is_file():
                continue
            status = probe(group, folder, details=False)
        except (OSError, ValueError):
            continue
        if not status["ready"]:
            continue
        major = status.get("cuda", {}).get("major")
        # A CUDA 13 driver can also run a complete CUDA 12 installation.
        if (cuda and major in (12, 13) and major <= cuda) or (not cuda and major is None):
            return folder
    return None


def _select(plan, changes, cancelled, probe, reused=None):
    targets = []
    for group, packages, section, field in (
        ("crispasr", (plan.crisp,), CRISPASR_SETTINGS, "crispasr_path"),
        ("llama", plan.llama, LOCAL_BACKEND, "llama_path"),
    ):
        default = packages[0].directory
        folder = _find(group, default, plan.cuda_major, cancelled, probe)
        if folder is None:
            targets.extend(packages)
        else:
            if reused is not None:
                reused.append({"engine": "CrispASR" if group == "crispasr" else "llama.cpp", "path": str(folder)})
            if folder != default.resolve():
                changes[section][field] = str(folder)
    return [*targets, *plan.models]


def install(plan, changes, parallel, cancelled, emit, probe):
    emit("progress", {"title": t("setup_check_engines"), "percent": -1, "checking": True})
    reused = []
    targets = _select(plan, changes, cancelled, probe, reused)
    if cancelled.is_set():
        raise DownloadCancelled
    rows = [dict(title=item.asset.filename, percent=-1, phase="queued") for item in targets]
    emit("progress", {"items": rows.copy(), "reused": reused, "checking": False})
    lock = Lock()

    def update(index, percent, phase):
        with lock:
            row = rows[index]
            if row["percent"] == percent and row["phase"] == phase:
                return
            rows[index] = dict(title=row["title"], percent=percent, phase=phase)
            emit("progress", {"items": rows.copy(), "verifying": False})

    def fetch(index):
        if cancelled.is_set():
            raise DownloadCancelled
        item = targets[index]
        asset, directory = item.asset, item.directory.resolve()

        def progress(percent):
            update(index, percent, "downloading")

        progress(-1)
        if asset.runtime_executable:
            retry = partial_path(asset, directory).is_file()
            prepare_download(asset, directory, cancelled, progress)
            update(index, 100, "staged")
            return retry
        download_asset(asset, directory, cancelled, progress, lambda: None)
        update(index, 100, "done")

    # Queue in catalog order. Keep the lock until every worker has stopped.
    with ThreadPoolExecutor(max_workers=parallel, thread_name_prefix="QuickSetup") as pool:
        futures = []
        pending = set()
        try:
            while pending or len(futures) < len(targets):
                if cancelled.is_set():
                    raise DownloadCancelled
                while len(pending) < parallel and len(futures) < len(targets):
                    future = pool.submit(fetch, len(futures))
                    futures.append(future)
                    pending.add(future)
                done, pending = wait(pending, return_when=FIRST_COMPLETED)
                for future in done:
                    future.result()
        except BaseException:
            cancelled.set()
            for future in pending:
                future.cancel()
            raise

    # Publish in order to avoid overlapping writes to the same engine directory.
    for index, item in enumerate(targets):
        if item.asset.runtime_executable:
            update(index, -1, "verifying")
            install_prepared((item.asset,), item.directory.resolve(), cancelled,
                             lambda: update(index, -1, "installing"),
                             keep_archive=True, retry=futures[index].result())
            update(index, 100, "done")
    return not cancelled.is_set()

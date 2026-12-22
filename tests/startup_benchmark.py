#!/usr/bin/env python3
"""Exercise LiveTranslate startup on Linux with real PyQt6, TCP and subprocesses.

Only Windows Terminal, WASAPI, CrispASR and llama.cpp are substituted. The
trace and contended profiles inject delays, so their times are not Windows
performance estimates. Projects are copied into scratch before starting.
"""
import argparse
from contextlib import contextmanager, nullcontext
import importlib.abc
import importlib.machinery
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import types


OFFSCREEN = {"asr": 0.10, "vad": 0.01, "llama": 0.12}
TRACE = {
    "terminal": 0.15, "tab": 0.10, "qt_import": 0.72, "pipeline_import": 0.60,
    "numpy_import": 0.24, "sdk_import": 0.33, "http_import": 0.10,
    "application": 0.33, "font": 1.22, "overlay": 0.30, "subtitle": 0.19,
    "audio_device": 0.13, "audio_open": 0.11, "dll": 0.28, "asr": 2.84,
    "vad": 0.02, "llama": 2.53,
}
PROFILES = {
    "offscreen": OFFSCREEN,
    "trace": TRACE,
    "qt-heavy": {**TRACE, "qt_import": TRACE["qt_import"] + TRACE["sdk_import"] + TRACE["http_import"],
                 "sdk_import": 0.0, "http_import": 0.0},
    "contended": {**TRACE, "serialize_loader": True, "serialize_models": True},
}
CASE = "LT_STARTUP_BENCH_CASE"
PROFILE = "LT_STARTUP_BENCH_PROFILE"
DRIVER = "LT_STARTUP_BENCH_DRIVER"
PYTHON = "LT_STARTUP_BENCH_PYTHON"


@contextmanager
def model_resource(profile):
    if not profile.get("serialize_models"):
        yield
        return
    import fcntl

    with (Path(os.environ[CASE]) / "model-resource.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


class DelayedLoader(importlib.abc.Loader):
    def __init__(self, loader, before, after):
        self.loader = loader
        self.before = before
        self.after = after

    def create_module(self, spec):
        return self.loader.create_module(spec)

    def exec_module(self, module):
        with self.before():
            self.loader.exec_module(module)
        if self.after is not None:
            self.after(module)


class StartupHooks(importlib.abc.MetaPathFinder):
    def __init__(self, profile, gui):
        self.profile = profile
        self.done = Path(os.environ[CASE]) / "startup-reported"
        self.shared_loader = threading.Lock()
        self.hooks = {"livetranslate.startup": (None, self.report_finished)}
        if gui:
            self.hooks.update({
                "PyQt6.QtWidgets": ("qt_import", self.patch_application),
                "PyQt6.QtGui": (None, self.patch_font_database),
                "livetranslate.pipeline.controller": ("pipeline_import", None),
                "livetranslate.asr.crispasr": (None, self.patch_asr),
                "livetranslate.ui.overlay": (None, self.delay_constructor("SubtitleOverlay", "overlay")),
                "livetranslate.ui.subtitle_window": (None, self.delay_constructor("SubtitleWindow", "subtitle")),
                "numpy": ("numpy_import", None),
                "openai": ("sdk_import", None),
                "httpx": ("http_import", None),
            })

    @contextmanager
    def before(self, delay):
        lock = self.shared_loader if delay == "qt_import" and self.profile.get("serialize_loader") else nullcontext()
        with lock:
            if delay and self.profile.get(delay):
                time.sleep(self.profile[delay])
            yield

    def find_spec(self, fullname, path, target=None):
        if fullname not in self.hooks:
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path, target)
        if spec is not None and spec.loader is not None:
            delay, after = self.hooks[fullname]
            spec.loader = DelayedLoader(spec.loader, lambda: self.before(delay), after)
        return spec

    def report_finished(self, module):
        report = module.StartupTrace._report_locked
        done = self.done

        def report_and_notify(trace):
            report(trace)
            if trace.ready.is_set():
                done.touch()

        module.StartupTrace._report_locked = report_and_notify

    def patch_application(self, module):
        from PyQt6.QtCore import QTimer

        done = self.done
        delay = self.profile.get("application", 0)
        class BenchApplication(module.QApplication):
            def __init__(self, *args, **kwargs):
                time.sleep(delay)
                super().__init__(*args, **kwargs)
                self.bench_exit = QTimer(self)
                self.bench_exit.timeout.connect(lambda: self.quit() if done.exists() else None)
                self.bench_exit.start(20)

        module.QApplication = BenchApplication

    def patch_font_database(self, module):
        families = module.QFontDatabase.families
        delay = self.profile.get("font", 0)

        def delayed_families(*args, **kwargs):
            time.sleep(delay)
            return families(*args, **kwargs)

        module.QFontDatabase.families = staticmethod(delayed_families)

    def delay_constructor(self, name, key):
        def patch(module):
            cls = getattr(module, name)
            init = cls.__init__
            delay = self.profile.get(key, 0)

            def delayed_init(obj, *args, **kwargs):
                time.sleep(delay)
                init(obj, *args, **kwargs)

            cls.__init__ = delayed_init

        return patch

    def patch_asr(self, module):
        profile = self.profile
        loader = self.shared_loader if profile.get("serialize_loader") else nullcontext()

        class FakeLibrary:
            def open_asr(self, *_):
                with model_resource(profile):
                    time.sleep(profile["asr"])
                return types.SimpleNamespace(close=lambda: None)

            def open_vad(self, *_):
                time.sleep(profile["vad"])
                return types.SimpleNamespace(close=lambda: None, probability=lambda _: 0.0)

        def get_library(_):
            with loader:
                time.sleep(profile.get("dll", 0))
            return FakeLibrary()

        module.get_library = get_library


def install_hooks():
    if CASE not in os.environ or "-m" not in sys.orig_argv:
        return
    module = sys.orig_argv[sys.orig_argv.index("-m") + 1]
    if module not in ("livetranslate.app", "livetranslate"):
        return
    profile = json.loads(os.environ[PROFILE])
    gui = module == "livetranslate.app"
    sys.meta_path.insert(0, StartupHooks(profile, gui))
    if not gui:
        return

    class Stream:
        def __init__(self, rate, channels, frames_per_buffer):
            self.rate = rate
            self.channels = channels
            self.frames_per_buffer = frames_per_buffer

        def get_read_available(self):
            return self.frames_per_buffer

        def read(self, frames, **_):
            time.sleep(frames / self.rate)
            return bytes(frames * self.channels * 4)

        def stop_stream(self):
            pass

        def close(self):
            pass

    class PyAudio:
        def __init__(self):
            time.sleep(profile.get("audio_device", 0))

        def get_host_api_count(self):
            return 1

        def get_host_api_info_by_index(self, _):
            return {"name": "WASAPI (benchmark)", "defaultOutputDevice": 0, "index": 0}

        def get_device_count(self):
            return 1

        def get_device_info_by_index(self, _):
            return {"name": "Benchmark loopback", "index": 0, "hostApi": 0,
                    "maxInputChannels": 2, "defaultSampleRate": 48000, "isLoopbackDevice": True}

        def open(self, *, rate, channels, frames_per_buffer, **_):
            time.sleep(profile.get("audio_open", 0))
            return Stream(rate, channels, frames_per_buffer)

        def terminate(self):
            pass

    audio = types.ModuleType("pyaudiowpatch")
    audio.paFloat32 = 1
    audio.PyAudio = PyAudio
    sys.modules["pyaudiowpatch"] = audio


def terminal(args):
    profile = json.loads(os.environ[PROFILE])
    time.sleep(profile.get("terminal" if "--bootstrap-port" in args else "tab", 0))
    subprocess.Popen(args[args.index("--suppressApplicationTitle") + 1:])
    return 0


def llama(args):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    profile = json.loads(os.environ[PROFILE])
    ready = threading.Event()

    class Health(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if ready.is_set() else 503)
            self.end_headers()
            self.wfile.write(b'{"status":"ok"}' if ready.is_set() else b'{"status":"loading model"}')

        def log_message(self, *_):
            pass

    def load():
        with model_resource(profile):
            time.sleep(profile["llama"])
        ready.set()

    with ThreadingHTTPServer(("127.0.0.1", int(args[args.index("--port") + 1])), Health) as server:
        threading.Thread(target=load, daemon=True).start()
        server.serve_forever()


def write_shim(path, mode):
    path.write_text(f'#!/bin/sh\nexec "${PYTHON}" "${DRIVER}" {mode} "$@"\n', encoding="utf-8")
    path.chmod(0o755)


def prepare_copy(source, root, helpers):
    root.mkdir()
    shutil.copytree(source / "livetranslate", root / "livetranslate",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (root / "data").mkdir()
    (root / "models").mkdir()
    runtime = root / "llama"
    runtime.mkdir()
    write_shim(runtime / "llama-server.exe", "--fake-llama")
    env = {**os.environ, DRIVER: str(Path(__file__).resolve()), PYTHON: sys.executable,
           "PATH": str(helpers) + os.pathsep + os.environ["PATH"],
           "PYTHONPATH": os.pathsep.join(filter(None, (str(helpers), str(Path(__file__).resolve().parent),
                                                        os.environ.get("PYTHONPATH")))),
           "QT_QPA_PLATFORM": "offscreen", "PYTHONUNBUFFERED": "1"}
    with socket.create_server(("127.0.0.1", 0)) as listener:
        port = listener.getsockname()[1]
    subprocess.run([sys.executable, "-c", """
import json
import sys
from pathlib import Path
from livetranslate.asr.local_settings import ASR_DEFAULT, ASR_MODELS, VAD_DEFAULT, VAD_MODELS
from livetranslate.translation.local.catalog import PLAMO_MODEL
for name in (ASR_MODELS[ASR_DEFAULT].filename, VAD_MODELS[VAD_DEFAULT].filename, PLAMO_MODEL):
    (Path("models") / name).touch()
Path("data/user_settings.json").write_text(json.dumps({
    "translation_backend": "llama_cpp_local",
    "llama_cpp_local": {"model": PLAMO_MODEL, "llama_path": "llama", "port": int(sys.argv[1])},
    "ui_lang": "en", "asr_language": "ja",
    "subtitle_mode": {"enabled": False},
}))
""", str(port)], cwd=root, env=env, check=True)
    return env


def run_once(root, base_env, profile, log_path):
    (root / "startup-reported").unlink(missing_ok=True)
    env = {**base_env, CASE: str(root), PROFILE: json.dumps(profile)}
    argv = [sys.executable, "-X", f"pycache_prefix={root / '__pycache__'}", "-m", "livetranslate"]
    with subprocess.Popen(argv, cwd=root, env=env, start_new_session=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace") as process:
        try:
            output, _ = process.communicate(timeout=25)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate()
            log_path.write_text(output, encoding="utf-8")
            raise RuntimeError(f"Startup timed out. Trace: {log_path}") from None
    log_path.write_text(output, encoding="utf-8")
    events = {name.strip(): float(t) for t, name in re.findall(r"^ T\+\s*([0-9.]+) ms\s+(.+)$", output, re.M)}
    if process.returncode or "Full pipeline ready" not in events:
        raise RuntimeError(f"Pipeline never became ready. Trace: {log_path}\n{output[-4500:]}")
    if "Read error (device may have changed)" in output:
        raise RuntimeError(f"The simulated audio device failed. Trace: {log_path}")
    if output.count("Local ASR loaded: backend=") != 1:
        raise RuntimeError(f"Expected one ASR model load. Trace: {log_path}")
    return events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("projects", nargs="+", help="label=/path/to/LiveTranslate")
    parser.add_argument("--profiles", nargs="+", choices=PROFILES, default=list(PROFILES))
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if sys.platform != "linux":
        parser.error("This harness substitutes Windows runtimes on Linux.")
    if args.runs < 1:
        parser.error("--runs must be positive.")
    from PyQt6 import QtCore
    print(f"Linux offscreen Qt {QtCore.QT_VERSION_STR}; production Python orchestration", flush=True)
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    projects = dict(item.split("=", 1) for item in args.projects)
    if any(not label.isascii() or not label.replace("-", "").isalnum() for label in projects):
        parser.error("Use short project labels containing letters, digits and hyphens.")
    with tempfile.TemporaryDirectory(prefix="lt-startup-bench-") as scratch:
        temp = Path(scratch)
        helpers = temp / "helpers"
        helpers.mkdir()
        (helpers / "sitecustomize.py").write_text("from startup_benchmark import install_hooks\ninstall_hooks()\n", encoding="utf-8")
        write_shim(helpers / "wt.exe", "--fake-terminal")
        roots = {label: temp / label for label in projects}
        envs = {label: prepare_copy(Path(source).resolve(), roots[label], helpers) for label, source in projects.items()}
        for label in projects:
            run_once(roots[label], envs[label], OFFSCREEN, output / f"{label}-warmup.log")
        results = {}
        for profile in args.profiles:
            rows = results[profile] = {label: [] for label in projects}
            for run in range(args.runs):
                order = list(projects)
                rotate = run % len(order)
                for label in order[rotate:] + order[:rotate]:
                    events = run_once(roots[label], envs[label], PROFILES[profile], output / f"{profile}-{label}-{run + 1}.log")
                    rows[label].append(events)
                    print(f"{profile:10} {label:12} #{run + 1} {events['Full pipeline ready']:8.1f} ms", flush=True)
            for label, series in rows.items():
                median = statistics.median(t["Full pipeline ready"] for t in series)
                print(f"{profile:10} {label:12} median {median:8.1f} ms", flush=True)
            (output / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fake-terminal"]:
        raise SystemExit(terminal(sys.argv[2:]))
    if sys.argv[1:2] == ["--fake-llama"]:
        raise SystemExit(llama(sys.argv[2:]))
    raise SystemExit(main())

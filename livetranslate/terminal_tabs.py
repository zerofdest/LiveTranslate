"""Terminal helpers: authenticated ASR log relay and native server ownership.

No supervisor, gateway, settings service or GUI imports are needed here.
"""
import json
import socket

from livetranslate.cuda import runtime_env
from livetranslate.config.defaults import LOCAL_HOST


def _run_asr_log_tab(port, token):
    with socket.create_connection((LOCAL_HOST, port), timeout=5) as connection:
        connection.sendall((token + "\n").encode("ascii"))
        connection.settimeout(None)
        with connection.makefile("rb") as stream:
            for line in stream:
                try:
                    message = json.loads(line)
                    if isinstance(message, str):
                        print(message, flush=True)
                except (ValueError, UnicodeError):
                    continue
    return 0


def _stop_server(process):
    import os
    import signal
    import subprocess

    if process.poll() is not None:
        return
    if os.name == "nt":
        try:
            process.send_signal(signal.CTRL_BREAK_EVENT)
            process.wait(timeout=3)
            return
        except (OSError, subprocess.TimeoutExpired):
            pass
    process.kill()
    process.wait(timeout=4)


MODEL_READY_TIMEOUT = 300  # seconds; health check, not a fixed startup delay


def _wait_server_ready(process, port, stop, report, timeout=MODEL_READY_TIMEOUT):
    import time
    import urllib.request

    deadline = time.monotonic() + timeout
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while not stop.is_set() and time.monotonic() < deadline:
        if process.poll() is not None:
            report("FAILED: llama.cpp exited before model ready")
            return
        try:
            with opener.open(f"http://{LOCAL_HOST}:{port}/health", timeout=1) as response:
                if response.status == 200 and json.load(response).get("status") == "ok":
                    if process.poll() is None and not stop.is_set():
                        report("llama.cpp model ready")
                    return
        except (OSError, ValueError, AttributeError):
            pass
        stop.wait(.2)
    if not stop.is_set():
        report("FAILED: llama.cpp model readiness timed out")


def _run_server_tab(port, token):
    import os
    import select
    import subprocess
    import threading
    import time
    from pathlib import Path

    from livetranslate.config.ipc import request

    with socket.create_connection((LOCAL_HOST, port), timeout=5) as connection:
        connection.sendall((token + "\n").encode("ascii"))
        with connection.makefile("rb", buffering=0) as stream:
            line = stream.readline(65536)
        if not line:
            return 0
        payload = json.loads(line)
        command = payload["command"]
        def report(event):
            # Use the bootstrap channel credentials, not Terminal's inherited
            # environment, which may belong to an older launcher generation.
            try:
                request(payload["trace_port"], payload["trace_token"], "startup_event",
                        event=event, at_ns=time.perf_counter_ns())
            except (OSError, ValueError):
                pass
        connection.settimeout(None)
        process = None
        health_thread = None
        stop = threading.Event()
        result = 1
        try:
            report("llama.cpp tab connected")
            for filename in (command[0], command[2]):
                if not Path(filename).is_file():
                    raise FileNotFoundError(filename)
            report("llama.cpp executable and model validated")
            backend_port = int(command[command.index("--port") + 1])
            # Do not mistake an already-running server for this model.
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as check:
                if os.name == "nt":
                    check.setsockopt(
                        socket.SOL_SOCKET,
                        socket.SO_EXCLUSIVEADDRUSE,
                        1,
                    )

                check.bind((LOCAL_HOST, backend_port))
            print(f"[llama.cpp] Starting {Path(command[2]).name}", flush=True)
            report("llama.cpp model load started")
            process = subprocess.Popen(
                command, cwd=Path(command[0]).parent, env=runtime_env(Path(command[0]).parent),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
            )
            import psutil

            try:
                created = psutil.Process(process.pid).create_time()
            except psutil.NoSuchProcess:
                pass
            else:
                connection.sendall(f"started {process.pid} {created}\n".encode("ascii"))
            health_thread = threading.Thread(target=_wait_server_ready,
                args=(process, backend_port, stop, report), daemon=True)
            health_thread.start()
            diagnostics_buffer = bytearray()
            while process.poll() is None:
                readable, _, _ = select.select([connection], [], [], 0.2)
                if not readable:
                    continue
                chunk = connection.recv(65536)
                if not chunk:
                    break
                diagnostics_buffer.extend(chunk)
                while b"\n" in diagnostics_buffer:
                    line, _, rest = diagnostics_buffer.partition(b"\n")
                    diagnostics_buffer = bytearray(rest)
                    try:
                        message = json.loads(line)
                        if isinstance(message, str):
                            print(message, flush=True)
                    except (ValueError, UnicodeError, OSError):
                        continue
            result = process.poll()
            if result is not None:
                report(f"FAILED: llama.cpp exited (code {result})")
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            report(f"FAILED: llama.cpp: {str(exc)[:300]}")
            print(f"[llama.cpp] {exc}", flush=True)
        finally:
            stop.set()
            if health_thread is not None:
                health_thread.join(2)
            if process is not None:
                _stop_server(process)
            try:
                connection.sendall(b"stopped\n")
            except OSError:
                pass
    return result or 0



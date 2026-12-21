"""Start LiveTranslate and manage its optional llama-server Terminal tab."""

from livetranslate.config.defaults import LOCAL_HOST

from livetranslate.config.defaults import HY_MT_OPTIONS, PLAMO_PROFILE, HYMT_PROFILE

import argparse
import json
import os
import secrets
import select
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import psutil

from livetranslate.translation.local.config import LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV, server_command
from livetranslate.paths import APP_DIR, PYCACHE_DIR, SETTINGS_FILE, GLOSSARY_INDEX_FILE, DATA_DIR, initialize_layout
from livetranslate.translation.local.catalog import PLAMO_MODELS
from livetranslate.translation.hymt.diagnostics import ConsoleRelay, console as hymt_console, ENV_PORT as LLAMA_LOG_PORT, ENV_TOKEN as LLAMA_LOG_TOKEN
from livetranslate.translation.hymt.gateway import HymtService, make_hymt_server
from livetranslate.translation.plamo.gateway import PlamoService, make_server
from livetranslate.translation.glossary import (
    GlossaryIndex, glossary_needs_update,
)
from livetranslate.config.service import SettingsService
from livetranslate.config.settings import _load_saved_settings
from livetranslate.config.snapshot import GatewaySettings
from livetranslate.config.normalize import startup_values
from livetranslate.config.ipc import SettingsChannel, request, PORT_ENV, TOKEN_ENV
from livetranslate.startup import ENTRY_NS, ORIGIN_ENV, StartupTrace
from livetranslate.asr.diagnostics import PORT_ENV as ASR_PORT_ENV, TOKEN_ENV as ASR_TOKEN_ENV

_IMPORTS_COMPLETED_NS = time.perf_counter_ns()


RESTART_EXIT_CODE = 75
LAUNCHED_ENV = "LIVETRANSLATE_LAUNCHED"


def _load_bootstrap():
    """Only the outermost managed launcher reads the settings file."""
    exists = SETTINGS_FILE.exists()
    started = time.perf_counter()
    saved = _load_saved_settings(SETTINGS_FILE) or {}
    print(f"[Settings] Bootstrap disk load: {(time.perf_counter() - started)*1000:.2f} ms", flush=True)
    return {"saved": saved, "exists": exists}


class SettingsCoordinator:
    """Supervisor settings cache and authenticated source-history dispatcher."""
    def __init__(self, bootstrap, gateway=None, profile=None, gateway_settings=None, trace=None):
        self.bootstrap = bootstrap
        self.gateway = gateway
        self.profile = profile
        self.gateway_settings = gateway_settings
        self.revision = 0
        self.restart = False
        self.trace = trace

    def dispatch(self, message):
        action = message["action"]
        if action == "bootstrap":
            return self.bootstrap
        if action == "startup_event" and self.trace is not None:
            self.trace.mark(message["event"], message["at_ns"])
            return {}
        if action == "startup_status":
            return self.trace.status() if self.trace is not None else {"translation_ready": False, "translation_failed": True}
        if action in ("history_record", "history_clear"):
            if self.gateway is None:
                raise ValueError("No managed local gateway")
            store = self.gateway.service.history_store
            if action == "history_clear":
                store.clear()
                return {}
            segment_id = message["segment_id"]
            store.record(segment_id, message["text"])
            return {"segment_id": segment_id}
        if action != "commit":
            raise ValueError("Unknown settings action")
        revision = message["revision"]
        saved = message["saved"]
        restart = message["restart"]
        if type(revision) is not int or revision <= 0 or not isinstance(saved, dict) or type(restart) is not bool:
            raise ValueError("Invalid settings commit")
        if revision < self.revision:
            raise ValueError("Stale settings commit")
        if revision == self.revision:
            if saved != self.bootstrap["saved"] or restart != self.restart:
                raise ValueError("Conflicting settings revision")
            return {"revision": revision}
        # Do not apply settings meant for a new process/model to this gateway.
        if self.gateway is not None and not restart:
            config = GatewaySettings.from_settings(saved, self.profile, revision)
            if config != self.gateway_settings:
                self.gateway.service.update_settings(config)
                self.gateway_settings = config
        self.bootstrap = {"saved": saved, "exists": True}
        self.revision = revision
        self.restart = restart
        return {"revision": revision}


def _python_module_command(module, *args):
    return [sys.executable, "-X", f"pycache_prefix={PYCACHE_DIR}", "-m", module, *args]


def _terminal_tab(terminal, window, title, *args):
    return [
        terminal, "-w", window, "new-tab", "-d", str(APP_DIR), "--title", title,
        "--suppressApplicationTitle", *_python_module_command("livetranslate", *args),
    ]


def _open_log_tab(terminal, window, app, title, mode, payload=None):
    """Authenticate the tab, then give it its per-generation startup payload."""
    token = secrets.token_hex(16)
    with socket.create_server((LOCAL_HOST, 0)) as listener:
        listener.settimeout(0.2)
        port = listener.getsockname()[1]
        tab = subprocess.Popen(_terminal_tab(terminal, window, title, mode, str(port), token))
        deadline = time.monotonic() + 10
        while app.poll() is None and time.monotonic() < deadline:
            result = tab.poll()
            if result is not None and result != 0:
                raise OSError(f"Windows Terminal exited with code {result}")
            try:
                connection, _ = listener.accept()
            except TimeoutError:
                continue
            try:
                connection.settimeout(1)
                with connection.makefile("rb") as stream:
                    authorized = stream.readline(100).strip() == token.encode("ascii")
                if authorized and app.poll() is None:
                    if payload is not None:
                        connection.sendall((json.dumps(payload) + "\n").encode("utf-8"))
                    return connection
            except OSError:
                pass
            connection.close()
    if app.poll() is None:
        raise TimeoutError(f"The {title} terminal tab did not connect")
    return None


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


def _stop_server_tab(connection):
    """Wait for the server tab to release its owned process before restarting."""
    if connection is None:
        return True
    identity = None
    with connection:
        try:
            connection.settimeout(8)
            try:
                connection.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            with connection.makefile("rb") as stream:
                message = stream.readline(128)
                if message.startswith(b"started "):
                    _, pid, created = message.split()
                    identity = int(pid), float(created)
                    message = stream.readline(128)
                if message == b"stopped\n":
                    return True
        except (OSError, ValueError):
            pass

    if identity is None:
        return False
    pid, created = identity
    try:
        process = psutil.Process(pid)
        if process.create_time() == created:
            process.wait(timeout=2)
    except psutil.NoSuchProcess:
        pass
    except psutil.Error:
        return False
    return True


def _stop_server(process):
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


def _is_plamo_command(command):
    return command is not None and Path(command[2]).name in PLAMO_MODELS


def _prepare_plamo_gateway(command, settings, console_writer=None):
    """Keep the UI port for /translate; move llama-server to loopback only."""
    command = command.copy()
    public_port = int(command[command.index("--port") + 1])
    # Reserve the public port before picking the private inference port.
    service = PlamoService(0, Path(command[2]).name, settings=settings, console_writer=console_writer)
    gateway = make_server(public_port, service)
    try:
        with socket.create_server((LOCAL_HOST, 0)) as internal:
            backend_port = internal.getsockname()[1]
        service.backend_port = backend_port
        command[command.index("--port") + 1] = str(backend_port)
        command[command.index("--host") + 1] = LOCAL_HOST
        # Give the raw completion API an explicit model identity.
        command.extend(("--alias", service.model))
        # PFML3 already contains its explicit BOS. Disable a second automatic
        # BOS on this private llama-server only, without modifying the GGUF.
        command.extend(("--override-kv", "tokenizer.ggml.add_bos_token=bool:false"))
        return command, gateway
    except BaseException:
        gateway.server_close()
        raise


MODEL_READY_TIMEOUT = 300  # seconds; health check, not a fixed startup delay


def _wait_server_ready(process, port, stop, report, timeout=MODEL_READY_TIMEOUT):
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
                command, cwd=Path(command[0]).parent,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
            )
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


def _prepare_committed_local(settings):
    """Migrate/recover the shared glossary index."""
    local = settings.get(LOCAL_BACKEND) or {}
    if local.get("glossary_path"):
        migrate = glossary_needs_update(local, local)
        recover = False
        if not migrate and local.get("glossary_enabled"):
            try:
                GlossaryIndex.load(GLOSSARY_INDEX_FILE, local.get("glossary_revision"))
            except (OSError, ValueError, UnicodeError):
                recover = True
        if migrate or recover:
            service = SettingsService(saved_settings=settings, path=SETTINGS_FILE,
                                      glossary_path=GLOSSARY_INDEX_FILE)
            result = service.commit_changes({}, origin="launcher",
                                            prepare_glossary=True, force_glossary=recover)
            if not result:
                raise OSError("Could not persist recovered glossary settings")
            if result.glossary_error:
                print(f"[llama.cpp] Glossary error: {result.glossary_error}; translating without glossary.", flush=True)
            settings = service.persisted_snapshot()
    return settings


def _prepare_hymt_gateway(command, settings, console_writer=hymt_console):
    """Keep llama-server on its configured port; reserve a separate GUI gateway."""
    backend_port = int(command[command.index("--port") + 1])
    temperature = (float(command[command.index("--temp") + 1])
                   if "--temp" in command else HY_MT_OPTIONS["temperature"])
    max_tokens = int(command[command.index("--n-predict") + 1])
    service = HymtService(backend_port, Path(command[2]).name,
                          temperature=temperature, max_tokens=max_tokens,
                          settings=settings, console_writer=console_writer)
    gateway = make_hymt_server(0, service)
    # If the backend port was available and happened to be selected by the OS,
    # release it and choose another while reserving the configured port.
    if gateway.server_port == backend_port:
        with gateway:
            replacement = make_hymt_server(0, service)
        gateway = replacement
    return gateway


def _close_gateway(gateway, worker):
    if gateway is not None:
        if worker is not None:
            gateway.shutdown()
            worker.join()
        gateway.server_close()


def _launch(window, bootstrap=None, trace=None):
    if trace is None:
        trace = StartupTrace()
        trace.mark("Launcher entry", ENTRY_NS)
        trace.mark("Launcher imports completed", _IMPORTS_COMPLETED_NS)
    terminal = shutil.which("wt.exe")
    if bootstrap is None:
        bootstrap = _load_bootstrap()
        trace.mark("Bootstrap settings loaded")
        # Remove the retired file once on upgrade, without reading its contents.
        try:
            (DATA_DIR / "source_history.txt").unlink(missing_ok=True)
        except OSError as error:
            print(f"[LiveTranslate] Could not remove legacy source history: {error}", flush=True)
    while True:
        is_local = bootstrap["saved"].get("translation_backend") == LOCAL_BACKEND
        if not window and terminal:
            name = f"LiveTranslate-{secrets.token_hex(6)}"
            # Windows Terminal creates a new Python process, not a child with
            # shared Python memory. Transfer the already-read snapshot once.
            coordinator = SettingsCoordinator(bootstrap)
            received = threading.Event()
            def handoff(message):
                if message.get("action") != "bootstrap":
                    raise ValueError("Expected bootstrap request")
                reply = coordinator.dispatch(message)
                reply = {**reply, "startup_origin": trace.origin, "startup_events": trace.events}
                received.set()
                return reply
            trace.mark("Main Terminal tab requested")
            with SettingsChannel(handoff) as channel:
                result = subprocess.call(_terminal_tab(
                    terminal, name, "LiveTranslate", "--window", name,
                    "--bootstrap-port", str(channel.port), "--bootstrap-token", channel.token))
                # wt.exe can exit immediately after dispatching a new tab.
                if result == 0 and not received.wait(30):
                    raise OSError("Terminal Launcher did not receive the settings bootstrap")
                return result
        if is_local and not terminal:
            print("[LiveTranslate] Windows Terminal (wt.exe) is needed to open the llama.cpp tab.", flush=True)

        if is_local:
            recovered = _prepare_committed_local(bootstrap["saved"])
            bootstrap = {"saved": recovered, "exists": bootstrap["exists"]}
        effective = startup_values(bootstrap["saved"])
        command = server_command(effective)
        trace.local_model = command is not None
        from livetranslate.startup import REQUIRED
        trace.required = REQUIRED + (("llama.cpp model ready",) if command is not None else ())
        trace.mark("Settings normalized")

        connection = relay = gateway = gateway_worker = None
        asr_connection = asr_relay = None
        tab_workers = []
        connections = {}
        profile = gateway_settings = None
        stopped = True
        env = {**os.environ, LAUNCHED_ENV: "1"}
        for key in (HYMT_GATEWAY_PORT_ENV, PORT_ENV, TOKEN_ENV, ASR_PORT_ENV, ASR_TOKEN_ENV, ORIGIN_ENV, LLAMA_LOG_PORT, LLAMA_LOG_TOKEN):
            env.pop(key, None)
        env[ORIGIN_ENV] = str(trace.origin)
        try:
            if window and terminal:
                try:
                    asr_relay = ConsoleRelay(ASR_PORT_ENV, ASR_TOKEN_ENV)
                    asr_relay.start_receiver()
                    env.update(asr_relay.environment())
                except OSError as error:
                    print(f"[LiveTranslate] ASR/VAD console unavailable: {error}", flush=True)
            if command is not None:
                # Keep both gateway services in the supervisor. The llama tab
                # owns only the native process and receives console diagnostics.
                # This avoids an additional cross-process settings update hop.
                writer = lambda message: print(message, flush=True)
                if window and terminal:
                    try:
                        relay = ConsoleRelay()
                        relay.start_receiver()
                        env.update(relay.environment())
                        writer = relay.write
                    except OSError as error:
                        print(f"[LiveTranslate] Console diagnostics unavailable: {error}", flush=True)
                if _is_plamo_command(command):
                    profile = PLAMO_PROFILE
                    gateway_settings = GatewaySettings.from_settings(effective, profile)
                    command, gateway = _prepare_plamo_gateway(command, gateway_settings, writer)
                    gateway.service._console(
                        f"[PLaMo] Gateway: http://{LOCAL_HOST}:{gateway.server_port}/translate; "
                        f"backend: {LOCAL_HOST}:{gateway.service.backend_port}"
                    )
                else:
                    profile = HYMT_PROFILE
                    gateway_settings = GatewaySettings.from_settings(effective, profile)
                    gateway = _prepare_hymt_gateway(command, gateway_settings, writer)
                    env[HYMT_GATEWAY_PORT_ENV] = str(gateway.server_port)
                gateway.startup_status = trace.status
                worker = threading.Thread(target=gateway.serve_forever, daemon=True)
                worker.start()
                gateway_worker = worker
                trace.mark("Gateway listening")
            coordinator = SettingsCoordinator(bootstrap, gateway, profile, gateway_settings, trace)
            with SettingsChannel(coordinator.dispatch) as channel:
                env.update(channel.environment())
                app = subprocess.Popen(_python_module_command("livetranslate.app"), cwd=APP_DIR, env=env)
                trace.mark("GUI process spawned")

                def open_tab(title, mode, tab_relay, payload=None):
                    try:
                        control = _open_log_tab(terminal, window, app, title, mode, payload)
                        if control is not None:
                            connections[title] = control
                            if tab_relay is not None:
                                tab_relay.start(control)
                            return
                    except (OSError, subprocess.SubprocessError) as error:
                        print(f"[LiveTranslate] Could not open {title}: {error}", flush=True)
                    if tab_relay is not None:
                        tab_relay.fallback()
                    if title == "llama.cpp" and app.poll() is None:
                        trace.mark("FAILED: llama.cpp terminal tab unavailable")

                def start_tab(title, mode, tab_relay, payload=None):
                    trace.mark(f"{title} tab requested")
                    worker = threading.Thread(target=open_tab, args=(title, mode, tab_relay, payload),
                                              name=f"Open-{title}", daemon=True)
                    tab_workers.append(worker)
                    worker.start()

                if asr_relay is not None:
                    start_tab("ASR & VAD", "--asr-log-tab", asr_relay)
                if command is not None:
                    if window and terminal:
                        start_tab("llama.cpp", "--server-tab", relay, {
                            "command": command, "trace_port": channel.port, "trace_token": channel.token})
                    else:
                        trace.mark("FAILED: llama.cpp Windows Terminal unavailable")
                try:
                    result = app.wait()
                except KeyboardInterrupt:
                    result = app.wait()
                finally:
                    for tab_worker in tab_workers:
                        tab_worker.join()
                    connection = connections.get("llama.cpp")
                    asr_connection = connections.get("ASR & VAD")
                    trace.finish()
            # The channel has joined any acknowledged commit before restart.
            bootstrap = coordinator.bootstrap
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            trace.mark(f"FAILED: Launcher: {str(error)[:250]}")
            trace.finish()
            raise
        finally:
            _close_gateway(gateway, gateway_worker)
            if relay is not None:
                relay.close()
            if asr_relay is not None:
                asr_relay.close()
            if asr_connection is not None:
                asr_connection.close()
            stopped = _stop_server_tab(connection)
        if not stopped:
            print("[LiveTranslate] Could not confirm that llama-server.exe exited.", flush=True)
            if result == RESTART_EXIT_CODE:
                return 1
        if result != RESTART_EXIT_CODE:
            return result
        print("[LiveTranslate] Restarting with committed in-memory settings...", flush=True)
        trace = StartupTrace(time.perf_counter_ns())
        trace.mark("Managed restart with committed settings")


def restart_after_exit():
    """Restart a GUI process launched outside the managed launcher."""
    subprocess.Popen(
        _python_module_command("livetranslate", "--wait-for", str(os.getpid())),
        cwd=APP_DIR,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--window")
    mode.add_argument("--server-tab", nargs=2, metavar=("PORT", "TOKEN"))
    mode.add_argument("--asr-log-tab", nargs=2, metavar=("PORT", "TOKEN"))
    mode.add_argument("--wait-for", type=int, metavar="PID")
    parser.add_argument("--bootstrap-port", type=int)
    parser.add_argument("--bootstrap-token")
    args = parser.parse_args()
    try:
        initialize_layout()
        if args.server_tab:
            return _run_server_tab(int(args.server_tab[0]), args.server_tab[1])
        if args.asr_log_tab:
            return _run_asr_log_tab(int(args.asr_log_tab[0]), args.asr_log_tab[1])
        if args.wait_for:
            try:
                psutil.Process(args.wait_for).wait()
            except psutil.NoSuchProcess:
                pass
        bootstrap = None
        trace = None
        if args.bootstrap_port is not None or args.bootstrap_token is not None:
            if args.bootstrap_port is None or not args.bootstrap_token:
                raise OSError("Incomplete launcher bootstrap")
            bootstrap = request(args.bootstrap_port, args.bootstrap_token, "bootstrap")
            trace = StartupTrace(bootstrap["startup_origin"], bootstrap["startup_events"])
            trace.mark("Terminal Launcher entry", ENTRY_NS)
            trace.mark("Terminal Launcher imports completed", _IMPORTS_COMPLETED_NS)
            trace.mark("Terminal Launcher bootstrap received")
            bootstrap = {"saved": bootstrap["saved"], "exists": bootstrap["exists"]}
        return _launch(args.window, bootstrap, trace)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"[LiveTranslate] {error}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())

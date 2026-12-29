"""Start LiveTranslate and manage its optional llama-server Terminal tab."""

from livetranslate.config.defaults import LOCAL_HOST, USER_DEFAULTS

from livetranslate.config.defaults import HY_MT_OPTIONS, PLAMO_PROFILE, HYMT_PROFILE

import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

from livetranslate.paths import APP_DIR, SETTINGS_FILE, GLOSSARY_INDEX_FILE, DATA_DIR, initialize_layout
from livetranslate.config.settings import SettingsReadError, _load_saved_settings, settings_file_present
from livetranslate.config.ipc import SettingsChannel, request, PORT_ENV, TOKEN_ENV
from livetranslate.startup import ENTRY_NS, ORIGIN_ENV, StartupTrace

from livetranslate.launch_entry import LAUNCHED_ENV, RESTART_EXIT_CODE, _python_module_command, main

_IMPORTS_COMPLETED_NS = time.perf_counter_ns()


def _settings_dialog(message, *, confirm=False):
    """The desktop UI does not exist yet. Never treat a dialog failure as consent."""
    if sys.platform == "win32":
        import ctypes
        # Yes/No with No selected, or a single error acknowledgement.
        flags = (0x04 | 0x30 | 0x100) if confirm else 0x10
        try:
            result = ctypes.windll.user32.MessageBoxW(None, message, "LiveTranslate", flags)
            if result:
                return confirm and result == 6  # IDYES
        except OSError:
            pass
    print(message, file=sys.stderr, flush=True)
    return False


def _backup_damaged_settings(error):
    from livetranslate.i18n import t

    if error.contents is None:
        _settings_dialog(str(error))
        return False
    path = error.path
    suffix = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(4)
    backup = path.with_name(f"{path.name}.{suffix}.bak")
    message = t("settings_repair_prompt").format(path=path, error=error.reason, backup=backup)
    if not _settings_dialog(message, confirm=True):
        return False
    try:
        # A repair could have happened while the dialog was open. Back up
        # exactly the file the user saw, with no JSON decoding or resaving.
        if path.read_bytes() != error.contents:
            raise OSError("Settings changed while the confirmation dialog was open.")
        if settings_file_present(backup):
            raise FileExistsError(str(backup))
        path.rename(backup)
    except OSError as exc:
        _settings_dialog(t("settings_read_failed").format(path=path, error=exc))
        return False
    print(f"[Settings] Backup saved to {backup}", flush=True)
    return True


def _load_bootstrap(path=None):
    """A failed read can never produce an existing file with default settings."""
    path = SETTINGS_FILE if path is None else path
    started = time.perf_counter()
    try:
        saved = _load_saved_settings(path) if settings_file_present(path) else None
    except SettingsReadError as exc:
        if not _backup_damaged_settings(exc):
            return None
        return {"saved": {}, "exists": False, "reset": True}
    print(f"[Settings] Bootstrap disk load: {(time.perf_counter() - started)*1000:.2f} ms", flush=True)
    return {"saved": saved or {}, "exists": saved is not None}


class SettingsCoordinator:
    """Supervisor settings cache and authenticated source-history dispatcher."""
    def __init__(self, bootstrap, gateway=None, profile=None, gateway_settings=None, trace=None):
        self.bootstrap = bootstrap
        self.gateway = gateway
        self.profile = profile
        self.gateway_settings = gateway_settings
        self.revision = 0
        self.restart = False
        self.update = None
        self.trace = trace

    def dispatch(self, message):
        action = message["action"]
        if action == "bootstrap":
            return self.bootstrap
        if action == "startup_event" and self.trace is not None:
            self.trace.mark(message["event"], message["at_ns"])
            return {}
        if action == "startup_events" and self.trace is not None:
            self.trace.mark_many(message["events"])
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
            store.record(segment_id, message["text"], replaces_segment_id=message.get("replaces_segment_id"))
            return {"segment_id": segment_id}
        if action != "commit":
            raise ValueError("Unknown settings action")
        revision = message["revision"]
        saved = message["saved"]
        restart = message["restart"]
        update = message.get("update")
        if type(revision) is not int or revision <= 0 or not isinstance(saved, dict) or type(restart) is not bool:
            raise ValueError("Invalid settings commit")
        if update is not None:
            if not restart or not isinstance(update, dict):
                raise ValueError("Invalid runtime update")
            from livetranslate.desktop.editor import runtime_plan
            runtime_plan(**update)
        if revision < self.revision:
            raise ValueError("Stale settings commit")
        if revision == self.revision:
            if saved != self.bootstrap["saved"] or restart != self.restart or update != self.update:
                raise ValueError("Conflicting settings revision")
            return {"revision": revision}
        # Do not apply settings meant for a new process/model to this gateway.
        if self.gateway is not None and not restart:
            from livetranslate.config.snapshot import GatewaySettings

            config = GatewaySettings.from_settings(saved, self.profile, revision)
            if config != self.gateway_settings:
                self.gateway.service.update_settings(config)
                self.gateway_settings = config
        self.bootstrap = {"saved": saved, "exists": True}
        self.revision = revision
        self.restart = restart
        self.update = update
        return {"revision": revision}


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
    import psutil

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


def _is_plamo_command(command):
    from livetranslate.assets import PLAMO_MODELS

    return command is not None and Path(command[2]).name in PLAMO_MODELS


def _prepare_plamo_gateway(command, settings, console_writer=None):
    """Keep the UI port for the Chat Completions gateway."""
    from livetranslate.translation.plamo.gateway import PlamoService, make_server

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


def _prepare_committed_local(settings, *, errors=None):
    """Migrate/recover the shared glossary index."""
    from livetranslate.translation.local.config import LOCAL_BACKEND

    local = settings.get(LOCAL_BACKEND) or {}
    if local.get("glossary_path"):
        from livetranslate.translation.glossary import GlossaryIndex, glossary_needs_update

        migrate = glossary_needs_update(local, local)
        recover = False
        if not migrate and local.get("glossary_enabled"):
            try:
                GlossaryIndex.load(GLOSSARY_INDEX_FILE, local.get("glossary_revision"))
            except (OSError, ValueError, UnicodeError):
                recover = True
        if migrate or recover:
            from livetranslate.config.service import SettingsService

            service = SettingsService(saved_settings=settings, path=SETTINGS_FILE,
                                      glossary_path=GLOSSARY_INDEX_FILE)
            result = service.commit_changes({}, origin="launcher",
                                            prepare_glossary=True, force_glossary=recover)
            if result.glossary_error:
                if errors is None:
                    raise ValueError(result.glossary_error)
                errors.append(result.glossary_error)
                return settings
            if not result:
                raise OSError(result.error or "Could not persist recovered glossary settings")
            settings = service.persisted_snapshot()
    return settings


def _prepare_hymt_gateway(command, settings, console_writer=None):
    """Keep llama-server on its configured port; reserve a separate GUI gateway."""
    from livetranslate.translation.hymt.diagnostics import console
    from livetranslate.translation.hymt.gateway import HymtService, make_hymt_server

    if console_writer is None:
        console_writer = console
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
        if bootstrap is None:
            return 1
        trace.mark("Bootstrap settings loaded")
        # Remove the retired file once on upgrade, without reading its contents.
        try:
            (DATA_DIR / "source_history.txt").unlink(missing_ok=True)
        except OSError as error:
            print(f"[LiveTranslate] Could not remove legacy source history: {error}", flush=True)
    while True:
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
        # First-run navigation is a separate GUI process: no normalized runtime
        # settings, native workers, gateways or diagnostic tabs until it succeeds.
        if not bootstrap["exists"]:
            result = subprocess.call(
                _python_module_command("livetranslate.first_run"), cwd=APP_DIR)
            if result != RESTART_EXIT_CODE:
                return result
            bootstrap = _load_bootstrap()
            if bootstrap is None:
                return 1
            if bootstrap.get("reset"):
                continue
            if not bootstrap["exists"] or not bootstrap["saved"]:
                raise OSError("Initial setup did not save user settings")
            trace = StartupTrace(time.perf_counter_ns())
            trace.mark("Initial setup completed; starting configured application")
        # Only the actual supervisor needs runtime settings, diagnostics or gateways.
        # The outer Launcher returns above immediately after the Terminal handoff.
        from livetranslate.translation.local.config import (
            LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV, gateway_url, server_command,
        )
        from livetranslate.config.normalize import startup_values
        from livetranslate.startup import REQUIRED
        from livetranslate.translation.hymt.diagnostics import ConsoleRelay, ENV_PORT as LLAMA_LOG_PORT, ENV_TOKEN as LLAMA_LOG_TOKEN
        from livetranslate.asr.diagnostics import PORT_ENV as ASR_PORT_ENV, TOKEN_ENV as ASR_TOKEN_ENV
        trace.mark("Supervisor runtime imports completed")

        is_local = bootstrap["saved"].get("translation_backend", USER_DEFAULTS["translation_backend"]) == LOCAL_BACKEND
        if is_local and not terminal:
            print("[LiveTranslate] Windows Terminal (wt.exe) is needed to open the llama.cpp tab.", flush=True)

        if is_local:
            errors = []
            recovered = _prepare_committed_local(bootstrap["saved"], errors=errors)
            bootstrap = {"saved": recovered, "exists": bootstrap["exists"]}
            if errors:
                bootstrap["glossaryError"] = errors[0]
        effective = startup_values(bootstrap["saved"])
        from livetranslate.desktop.editor import startup_repair
        repair = startup_repair(effective)
        if repair:
            from livetranslate.desktop.host import Desktop
            from livetranslate.desktop.setup import Setup
            from livetranslate.i18n import get_lang, set_lang
            set_lang(effective.get("ui_lang", get_lang()))
            wizard = Setup(bootstrap["saved"], repair)
            result = Desktop().run(wizard, setup=True)
            if not wizard.saved:
                return result
            bootstrap = {"saved": wizard.service.persisted_snapshot(), "exists": True}
            trace = StartupTrace(time.perf_counter_ns())
            trace.mark("Runtime settings repaired")
            continue
        command = server_command(effective)
        trace.local_model = command is not None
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
                from livetranslate.config.snapshot import GatewaySettings

                # Keep the selected gateway service in the supervisor. The llama tab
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
                        f"[PLaMo] Gateway: {gateway_url(gateway.server_port)}; "
                        f"backend: {LOCAL_HOST}:{gateway.service.backend_port}"
                    )
                else:
                    profile = HYMT_PROFILE
                    gateway_settings = GatewaySettings.from_settings(effective, profile)
                    gateway = _prepare_hymt_gateway(command, gateway_settings, writer)
                    env[HYMT_GATEWAY_PORT_ENV] = str(gateway.server_port)
                    gateway.service._console(
                        f"[Hy-MT3] Gateway: {gateway_url(gateway.server_port)}; "
                        f"backend: {LOCAL_HOST}:{gateway.service.backend_port}"
                    )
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
        if result == RESTART_EXIT_CODE and coordinator.update is not None:
            # The GUI process (including ctypes-loaded ASR DLLs) and the owned
            # llama-server are both gone. Only now install into the live path.
            from livetranslate.desktop.editor import Downloads, validate
            from livetranslate.desktop.host import Desktop
            from livetranslate.desktop.setup import Setup
            from livetranslate.i18n import set_lang, get_lang
            current = startup_values(bootstrap["saved"])
            set_lang(current.get("ui_lang", get_lang()))
            group = coordinator.update["group"].removesuffix("_cuda")
            error = None
            try:
                def progress(event, data):
                    if event == "progress":
                        phase = "Installing" if data.get("installing") else "Verifying"
                        print(f"[LiveTranslate] {phase}: {data['title']}", flush=True)
                if not Downloads(progress).resume_runtime(coordinator.update):
                    raise OSError("Runtime installation cancelled")
                checks = validate(current)
                group = next((key for key, status in checks.items() if not status["ready"]), None)
            except Exception as exc:
                error = str(exc) or type(exc).__name__
                print(f"[LiveTranslate] Runtime update failed: {error}", flush=True)
            if error or group:
                # Keep the committed settings accessible and avoid starting a
                # partially installed engine or missing dependency.
                wizard = Setup(bootstrap["saved"], group or "crispasr", update_error=error)
                result = Desktop().run(wizard, setup=True)
                if not wizard.saved:
                    return result
                bootstrap = {"saved": wizard.service.persisted_snapshot(), "exists": True}
        if result != RESTART_EXIT_CODE:
            return result
        print("[LiveTranslate] Restarting with committed in-memory settings...", flush=True)
        trace = StartupTrace(time.perf_counter_ns())
        trace.mark("Managed restart with committed settings")


def _run_launcher(args, entry_ns):
    initialize_layout()
    if args.wait_for:
        import psutil

        try:
            psutil.Process(args.wait_for).wait()
        except psutil.NoSuchProcess:
            pass
    bootstrap = None
    if args.bootstrap_port is not None or args.bootstrap_token is not None:
        if args.bootstrap_port is None or args.bootstrap_token is None:
            raise OSError("Incomplete launcher bootstrap")
        bootstrap = request(args.bootstrap_port, args.bootstrap_token, "bootstrap")
        trace = StartupTrace(bootstrap["startup_origin"], bootstrap["startup_events"])
        trace.mark("Terminal Launcher entry", entry_ns)
        trace.mark("Terminal Launcher imports completed", max(entry_ns, _IMPORTS_COMPLETED_NS))
        trace.mark("Terminal Launcher bootstrap received")
        bootstrap = {"saved": bootstrap["saved"], "exists": bootstrap["exists"]}
    else:
        trace = StartupTrace(entry_ns)
        trace.mark("Launcher entry", entry_ns)
        trace.mark("Launcher imports completed", max(entry_ns, _IMPORTS_COMPLETED_NS))
    return _launch(args.window, bootstrap, trace)


if __name__ == "__main__":
    sys.exit(main())

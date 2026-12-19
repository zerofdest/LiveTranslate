"""Start LiveTranslate and manage its optional llama-server Terminal tab."""

from livetranslate.config.defaults import LOCAL_HOST

from livetranslate.config.defaults import LOCAL_TRANSLATION_DEFAULTS, HY_MT_OPTIONS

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
from pathlib import Path

import psutil

from livetranslate.translation.local.config import LOCAL_BACKEND, HYMT_GATEWAY_PORT_ENV, server_command
from livetranslate.paths import APP_DIR, PYCACHE_DIR, SETTINGS_FILE, GLOSSARY_INDEX_FILE, initialize_layout
from livetranslate.translation.local.catalog import PLAMO_MODELS
from livetranslate.translation.hymt.diagnostics import ConsoleRelay, console as hymt_console
from livetranslate.translation.hymt.gateway import HymtService, make_hymt_server
from livetranslate.translation.plamo.gateway import PlamoService, make_server
from livetranslate.translation.history import clear_history
from livetranslate.translation.glossary import (
    GlossaryIndex, glossary_needs_update,
)
from livetranslate.config.service import SettingsService


RESTART_EXIT_CODE = 75
LAUNCHED_ENV = "LIVETRANSLATE_LAUNCHED"


def _saved_command():
    try:
        settings = json.loads(SETTINGS_FILE.read_text(encoding="utf-8-sig"))
        return server_command(settings)
    except FileNotFoundError:
        return None
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError) as error:
        print(f"[LiveTranslate] Could not read local launch settings: {error}", flush=True)
        return None


def _python_module_command(module, *args):
    return [sys.executable, "-X", f"pycache_prefix={PYCACHE_DIR}", "-m", module, *args]


def _terminal_tab(terminal, window, title, *args):
    return [
        terminal, "-w", window, "new-tab", "-d", str(APP_DIR), "--title", title,
        "--suppressApplicationTitle", *_python_module_command("livetranslate", *args),
    ]


def _open_server_tab(terminal, window, app, command):
    executable, _, model = command[:3]
    for filename in (executable, model):
        if not Path(filename).is_file():
            print(f"[LiveTranslate] File not found: {filename}", flush=True)
            return None

    token = secrets.token_hex(16)
    with socket.create_server((LOCAL_HOST, 0)) as listener:
        listener.settimeout(0.2)
        port = listener.getsockname()[1]
        tab = subprocess.Popen(
            _terminal_tab(terminal, window, "llama.cpp", "--server-tab", str(port), token)
        )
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
                    connection.sendall((json.dumps(command) + "\n").encode("utf-8"))
                    return connection
            except OSError:
                pass
            connection.close()

    if app.poll() is None:
        raise TimeoutError("The llama.cpp terminal tab did not connect")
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


def _prepare_plamo_gateway(command):
    """Keep the UI port for /translate; move llama-server to loopback only."""
    command = command.copy()
    public_port = int(command[command.index("--port") + 1])
    # Reserve the public port before picking the private inference port.
    service = PlamoService(0, Path(command[2]).name)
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


def _run_server_tab(port, token):
    with socket.create_connection((LOCAL_HOST, port), timeout=5) as connection:
        connection.sendall((token + "\n").encode("ascii"))
        with connection.makefile("rb") as stream:
            line = stream.readline(65536)
        if not line:
            return 0
        command = json.loads(line)
        connection.settimeout(None)
        process = None
        result = None
        gateway = gateway_thread = None
        try:
            if _is_plamo_command(command):
                command, gateway = _prepare_plamo_gateway(command)
                print(f"[PLaMo] Gateway: http://{LOCAL_HOST}:{gateway.server_port}/translate; "
                      f"backend: {LOCAL_HOST}:{gateway.service.backend_port}", flush=True)
            print(f"[llama.cpp] Starting {Path(command[2]).name}", flush=True)
            process = subprocess.Popen(
                command, cwd=Path(command[0]).parent,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
            )
            if gateway is not None:
                gateway_thread = threading.Thread(target=gateway.serve_forever, daemon=True)
                gateway_thread.start()
            try:
                created = psutil.Process(process.pid).create_time()
            except psutil.NoSuchProcess:
                pass
            else:
                connection.sendall(f"started {process.pid} {created}\n".encode("ascii"))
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
                        # Console diagnostics must not stop the model server.
                        continue
            result = process.poll()
        finally:
            if gateway is not None:
                if gateway_thread is not None:
                    gateway.shutdown()
                    gateway_thread.join()
                gateway.server_close()
            if process is not None:
                _stop_server(process)
            try:
                connection.sendall(b"stopped\n")
            except OSError:
                pass
    return result or 0


def _prepare_committed_local():
    """Migrate/recover the shared index and reset shared local source history."""
    settings = json.loads(SETTINGS_FILE.read_text(encoding="utf-8-sig"))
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
    clear_history(context_turns=local.get("context_turns", LOCAL_TRANSLATION_DEFAULTS["context_turns"]))


def _prepare_hymt_gateway(command, console_writer=hymt_console):
    """Keep llama-server on its configured port; reserve a separate GUI gateway."""
    backend_port = int(command[command.index("--port") + 1])
    temperature = (float(command[command.index("--temp") + 1])
                   if "--temp" in command else HY_MT_OPTIONS["temperature"])
    max_tokens = int(command[command.index("--n-predict") + 1])
    service = HymtService(backend_port, Path(command[2]).name,
                          temperature=temperature, max_tokens=max_tokens,
                          settings_path=SETTINGS_FILE, console_writer=console_writer)
    gateway = make_hymt_server(0, service)
    # If the backend port was available and happened to be selected by the OS,
    # release it and choose another while reserving the configured port.
    if gateway.server_port == backend_port:
        with gateway:
            replacement = make_hymt_server(0, service)
        gateway = replacement
    return gateway


def _close_hymt_gateway(gateway, worker):
    if gateway is not None:
        if worker is not None:
            gateway.shutdown()
            worker.join()
        gateway.server_close()


def _launch(window):
    terminal = shutil.which("wt.exe")
    while True:
        command = _saved_command()
        if command is not None and not window and terminal:
            name = f"LiveTranslate-{secrets.token_hex(6)}"
            return subprocess.call(_terminal_tab(terminal, name, "LiveTranslate", "--window", name))
        if command is not None and not terminal:
            print("[LiveTranslate] Windows Terminal (wt.exe) is needed to open the llama.cpp tab.", flush=True)

        if command is not None:
            _prepare_committed_local()

        connection = None
        relay = None
        hymt_gateway = hymt_worker = None
        env = {**os.environ, LAUNCHED_ENV: "1"}
        env.pop(HYMT_GATEWAY_PORT_ENV, None)
        try:
            if command is not None and not _is_plamo_command(command):
                writer = print
                if window and terminal:
                    try:
                        relay = ConsoleRelay()
                        relay_env = relay.environment()
                        def writer(message):
                            hymt_console(message, environment=relay_env)
                    except OSError as error:
                        print(f"[LiveTranslate] Hy-MT3 console diagnostics unavailable: {error}", flush=True)
                hymt_gateway = _prepare_hymt_gateway(command, writer)
                worker = threading.Thread(target=hymt_gateway.serve_forever, daemon=True)
                worker.start()
                hymt_worker = worker
                env[HYMT_GATEWAY_PORT_ENV] = str(hymt_gateway.server_port)
            app = subprocess.Popen(_python_module_command("livetranslate.app"), cwd=APP_DIR, env=env)
        except BaseException:
            _close_hymt_gateway(hymt_gateway, hymt_worker)
            if relay is not None:
                relay.close()
            raise
        try:
            if command is not None and window and terminal:
                try:
                    connection = _open_server_tab(terminal, window, app, command)
                    if connection is not None and relay is not None:
                        relay.start(connection)
                except OSError as error:
                    print(f"[LiveTranslate] Could not open the llama.cpp tab: {error}", flush=True)
            result = app.wait()
        except KeyboardInterrupt:
            result = app.wait()
        finally:
            try:
                _close_hymt_gateway(hymt_gateway, hymt_worker)
                if relay is not None:
                    relay.close()
                stopped = _stop_server_tab(connection)
            finally:
                # Also clean up if the GUI process exited without a graceful shutdown.
                if app.poll() is not None:
                    clear_history()
        if not stopped:
            print("[LiveTranslate] Could not confirm that llama-server.exe exited.", flush=True)
            if result == RESTART_EXIT_CODE:
                return 1
        if result != RESTART_EXIT_CODE:
            return result
        print("[LiveTranslate] Restarting...", flush=True)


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
    mode.add_argument("--wait-for", type=int, metavar="PID")
    args = parser.parse_args()
    try:
        initialize_layout()
        if args.server_tab:
            return _run_server_tab(int(args.server_tab[0]), args.server_tab[1])
        if args.wait_for:
            try:
                psutil.Process(args.wait_for).wait()
            except psutil.NoSuchProcess:
                pass
        return _launch(args.window)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"[LiveTranslate] {error}", file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())

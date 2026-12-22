"""Generation-scoped startup trace and readiness over authenticated settings IPC.

Python's perf_counter_ns uses the same clock across Windows processes (3.10+).
Record the timestamp at the producer, rather than when an IPC packet arrives.
"""
import os
import threading
import time

ENTRY_NS = time.perf_counter_ns()

from contextlib import contextmanager

from livetranslate.config.ipc import managed_request
ORIGIN_ENV = "LIVETRANSLATE_STARTUP_ORIGIN_NS"
REQUIRED = ("GUI ready", "Audio ready", "ASR model ready", "Silero VAD ready",
            "Translation client ready", "Pipeline workers ready", "Active ASR/VAD session ready")
DURATIONS = (
    ("Minimal bootstrap imports", "GUI process entry", "Minimal bootstrap imports completed"),
    ("GUI imports", "GUI imports started", "GUI imports completed"),
    ("GUI initialization", "GUI initialization started", "GUI ready"),
    ("Qt language setup", "QApplication initialized", "Qt language configured"),
    ("QApplication", "GUI initialization started", "QApplication initialized"),
    ("Qt font-family enumeration", "Qt language configured", "Qt font families enumerated"),
    ("Application font assignment", "Qt font families enumerated", "Application font configured"),
    ("Application icon", "Application font configured", "Application icon configured"),
    ("Settings initialization", "Application icon configured", "Effective settings initialized"),
    ("Log window setup", "Effective settings initialized", "Log window initialized"),
    ("Settings panel shell", "Log window initialized", "Settings panel initialized"),
    ("Overlay construction", "Settings panel initialized", "Overlay constructed"),
    ("Overlay first show", "Overlay show called", "Overlay initialized"),
    ("Subtitle window setup", "Overlay initialized", "Subtitle window initialized"),
    ("Event loop to startup callback", "GUI event loop entered", "Startup callback entered"),
    ("Initial settings publication", "Startup callback entered", "Initial settings published"),
    ("After translation client", "Translation client ready", "Initial settings published"),
    ("Runtime overlay style", "Runtime settings received", "Runtime overlay style applied"),
    ("Runtime audio selection", "Runtime overlay style applied", "Runtime audio settings applied"),
    ("Runtime ASR configuration", "Runtime audio settings applied", "Runtime ASR configured"),
    ("Runtime translator settings", "Runtime ASR configured", "Runtime translator settings applied"),
    ("Transcript preference", "Runtime translator settings applied", "Runtime transcript preference applied"),
    ("Pipeline start call", "Initial settings published", "Pipeline start returned"),
    ("Audio device setup", "Audio device initialization started", "Audio device initialized"),
    ("CrispASR DLL initialization", "CrispASR DLL initialization started", "CrispASR DLL loaded"),
    ("Audio initialization", "Audio initialization started", "Audio ready"),
    ("ASR model load", "ASR model load started", "ASR model ready"),
    ("VAD model load", "VAD model load started", "Silero VAD ready"),
    ("Translation model load", "llama.cpp model load started", "llama.cpp model ready"),
)
_local_trace = None
_gui_events = threading.local()


class StartupTrace:
    def __init__(self, origin=ENTRY_NS, events=None, *, local_model=False):
        self.origin = origin
        self.events = dict(events or {})
        self.required = REQUIRED + (("llama.cpp model ready",) if local_model else ())
        self.local_model = local_model
        self.lock = threading.Lock()
        self.ready = threading.Event()
        self.failed = threading.Event()
        self.translation_ready = threading.Event()
        self.translation_failed = threading.Event()
        self.reported = False

    def mark(self, event, at_ns=None):
        timestamp = time.perf_counter_ns() if at_ns is None else at_ns
        self.mark_many(((event, timestamp),))

    def mark_many(self, events):
        if not isinstance(events, (list, tuple)) or len(events) > 128:
            raise ValueError("Invalid startup trace batch")
        for item in events:
            if not isinstance(item, (list, tuple)) or len(item) != 2:
                raise ValueError("Invalid startup trace event")
            event, at_ns = item
            if not isinstance(event, str) or len(event) > 500 or type(at_ns) is not int or at_ns < self.origin:
                raise ValueError("Invalid startup trace event")

        with self.lock:
            for event, at_ns in events:
                if event == "llama.cpp model ready":
                    self.translation_ready.set()
                if event.startswith("FAILED: llama.cpp"):
                    self.translation_failed.set()
                if self.reported:
                    continue
                # The GUI batch may arrive after a worker's report of the
                # same milestone. Keep the first producer timestamp.
                new_event = event not in self.events
                self.events[event] = min(self.events.get(event, at_ns), at_ns)
                if new_event and event.startswith("FAILED:"):
                    self.failed.set()
                    print(f"[Startup] {event}", flush=True)
            if not self.reported:
                self._maybe_report_locked()

    def _maybe_report_locked(self):
        if all(key in self.events for key in self.required) and not self.failed.is_set():
            self.events["Full pipeline ready"] = max(self.events[key] for key in self.required)
            self.ready.set()
            self._report_locked()
        elif self.failed.is_set():
            # Report as soon as each independent branch has resolved.
            gui = "GUI ready" in self.events or any(k.startswith("FAILED: GUI") for k in self.events)
            audio = "Audio ready" in self.events or any(k.startswith(("FAILED: Audio", "FAILED: GUI")) for k in self.events)
            asr = "Silero VAD ready" in self.events or any(k.startswith(("FAILED: ASR", "FAILED: VAD")) for k in self.events)
            tl = not self.local_model or self.translation_ready.is_set() or self.translation_failed.is_set()
            if gui and audio and asr and tl:
                self._report_locked()

    def status(self):
        return {"translation_ready": self.translation_ready.is_set(),
                "translation_failed": self.translation_failed.is_set()}

    def finish(self):
        with self.lock:
            if not self.reported:
                self._report_locked()

    def _report_locked(self):
        self.reported = True
        lines = ["\n================ LiveTranslate Startup ================="]
        for event, timestamp in sorted(self.events.items(), key=lambda item: item[1]):
            lines.append(f" T+{(timestamp-self.origin)/1e6:10.3f} ms  {event}")
        lines.append("--------------------------------------------------------")
        for title, start, end in DURATIONS:
            if start in self.events and end in self.events:
                lines.append(f" {title:28}: {(self.events[end]-self.events[start])/1e6:10.3f} ms")
        if self.ready.is_set():
            lines.append(f" {'Total startup duration':28}: {(self.events['Full pipeline ready']-self.origin)/1e6:10.3f} ms")
        else:
            lines.append(" Full pipeline not ready; missing: " + ", ".join(k for k in self.required if k not in self.events))
        lines.append("========================================================")
        print("\n".join(lines), flush=True)


def use_local_trace(trace):
    global _local_trace
    _local_trace = trace


def finish_local_trace():
    global _local_trace
    if _local_trace is not None:
        _local_trace.finish()
        _local_trace = None


def _send_gui_events(events):
    if not events:
        return
    try:
        if os.environ.get(ORIGIN_ENV):
            managed_request("startup_events", events=events)
        elif _local_trace is not None:
            _local_trace.mark_many(events)
    except (OSError, ValueError, TypeError):
        pass


@contextmanager
def collect_gui_startup():
    """Record main-thread events locally and publish them after pipeline start.

    ASR/VAD and llama.cpp still report from their own threads/processes.
    A Python startup failure flushes the partial timeline before the GUI exits.
    """
    events = []
    _gui_events.pending = events
    reporter = None

    def publish():
        nonlocal reporter
        if _gui_events.pending is None:
            return
        _gui_events.pending = None
        if events:
            worker = threading.Thread(
                target=_send_gui_events, args=(events,), name="GUI-Startup-Trace", daemon=True,
            )
            try:
                worker.start()
            except RuntimeError:
                # A diagnostic failure must not interrupt the Qt slot.
                return
            reporter = worker

    try:
        yield publish
    finally:
        _gui_events.pending = None
        if reporter is None:
            _send_gui_events(events)
        else:
            # The supervisor keeps its channel open until this process exits.
            reporter.join(timeout=3.5)


def gui_step(event):
    """An extra measurement only while the GUI is collecting startup events."""
    events = getattr(_gui_events, "pending", None)
    if events is not None:
        events.append((event, time.perf_counter_ns()))


def mark(event, at_ns=None):
    """Record at the producer; diagnostic failures must not interrupt inference."""
    timestamp = time.perf_counter_ns() if at_ns is None else at_ns
    events = getattr(_gui_events, "pending", None)
    if events is not None:
        events.append((event, timestamp))
        return
    try:
        if os.environ.get(ORIGIN_ENV):
            managed_request("startup_event", event=event, at_ns=timestamp)
        elif _local_trace is not None:
            _local_trace.mark(event, timestamp)
    except (OSError, ValueError, TypeError):
        pass


class TranslationReadiness:
    """A GUI-side event mirror; never wait on the Qt thread."""
    def __init__(self, *, required):
        self.ready = threading.Event()
        self.failed = threading.Event()
        self.stopped = threading.Event()
        if not required:
            self.ready.set()
        else:
            threading.Thread(target=self._poll, name="Translation-Readiness", daemon=True).start()

    def _poll(self):
        failures = 0
        while not self.stopped.is_set():
            try:
                state = managed_request("startup_status")
                failures = 0
                if state["translation_failed"]:
                    self.failed.set()
                    return
                if state["translation_ready"]:
                    self.ready.set()
                    return
            except (OSError, ValueError, KeyError):
                # Allow a transient busy control channel, but never wait
                # indefinitely on a dead supervisor.
                failures += 1
                if failures >= 3:
                    self.failed.set()
                    return
            self.stopped.wait(.2)

    def wait(self):
        while not self.failed.is_set() and not self.stopped.is_set():
            if self.ready.wait(.1):
                return True
        return self.ready.is_set() and not self.failed.is_set()

    def close(self):
        self.stopped.set()

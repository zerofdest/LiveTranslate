"""CrispASR Realtime transport for server VAD and commit-only ASR."""

import asyncio
import base64
import json
import logging
import threading
from collections import deque

import numpy as np
from websockets.asyncio.client import connect
from websockets.exceptions import WebSocketException
from websockets.uri import parse_uri

log = logging.getLogger("LiveTranslate.ASR.CrispASR")

DEFAULT_CRISPASR_URL = "ws://127.0.0.1:8082/v1/realtime"
SAMPLE_RATE = 16000
_MAX_QUEUED_SAMPLES = 12 * SAMPLE_RATE
_COMMIT = '{"type":"input_audio_buffer.commit"}'


class CrispASREngine:
    """Keep socket I/O off the capture thread and replace sessions at source boundaries."""

    def __init__(self, url, max_speech_duration, on_result, on_connection):
        parse_uri(url)
        self.url = url
        self.on_result = on_result
        self.on_connection = on_connection
        self._session = None
        self.set_max_speech_duration(max_speech_duration)

    def start(self, generation):
        self.suspend()
        session = _CaptureSession(self, generation)
        self._session = session
        session.thread.start()

    @property
    def vad_status(self):
        session = self._session
        return session.vad_status if session is not None else None

    def feed_audio(self, chunk):
        session = self._session
        if session is not None:
            session.feed_audio(chunk)

    def set_max_speech_duration(self, seconds):
        self.max_samples = max(1, round(float(seconds) * SAMPLE_RATE))
        session = self._session
        if session is not None:
            session.wake_sender()

    def suspend(self):
        session, self._session = self._session, None
        if session is not None:
            session.cancel()
        return session

    def shutdown(self):
        session = self.suspend()
        if session is not None:
            session.thread.join(timeout=1.5)

    def finish(self, timeout=10.0):
        session = self._session
        if session is None:
            return
        session.finish()
        session.thread.join(timeout=timeout)
        if session.thread.is_alive():
            log.warning("Timed out waiting for CrispASR's final transcription")
            self.shutdown()


class _CaptureSession:
    """Own the PCM queue and WebSocket for one uninterrupted capture session."""

    def __init__(self, engine, generation):
        self._engine = engine
        self._generation = generation
        self._lock = threading.Lock()
        self._audio = deque()
        self._queued_samples = 0
        self._overloaded = False
        self._connected = False
        self._vad_status = None
        self._finishing = False
        self._cancelled = False
        self._loop = None
        self.thread = threading.Thread(target=self._run_thread, name="CrispASR", daemon=True)

    @property
    def vad_status(self):
        with self._lock:
            return self._vad_status if self._connected and not self._cancelled else None

    def feed_audio(self, chunk):
        with self._lock:
            if not self._connected or self._finishing or self._cancelled or self._overloaded:
                return
            self._queued_samples += len(chunk)
            if self._queued_samples > _MAX_QUEUED_SAMPLES:
                self._overloaded = True
            else:
                self._audio.append(chunk)
            self._loop.call_soon_threadsafe(self._wake.set)

    def wake_sender(self):
        with self._lock:
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self._wake.set)

    def cancel(self):
        with self._lock:
            self._cancelled = True
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self._task.cancel)

    def finish(self):
        with self._lock:
            self._finishing = True
            if self._loop is not None:
                callback = self._wake.set if self._connected else self._task.cancel
                self._loop.call_soon_threadsafe(callback)

    def _run_thread(self):
        try:
            asyncio.run(self._run())
        except asyncio.CancelledError:
            pass

    async def _run(self):
        with self._lock:
            if self._cancelled or self._finishing:
                return
            self._loop = asyncio.get_running_loop()
            self._task = asyncio.current_task()
            self._wake = asyncio.Event()
        last_error = None
        try:
            while not self._finishing:
                try:
                    async with connect(self._engine.url, open_timeout=3, close_timeout=0.5,
                                       ping_interval=None, proxy=None) as socket:
                        await self._check_session(socket)
                        with self._lock:
                            self._connected = True
                            self._vad_status = "SILENCE"
                        self._engine.on_connection(self._generation, True)
                        log.info("CrispASR connected with server VAD and commit-only transcription")
                        last_error = None
                        await self._exchange(socket)
                except (OSError, ValueError, WebSocketException) as exc:
                    if self._finishing or str(exc) != last_error:
                        log.warning("CrispASR connection: %s", exc)
                    self._engine.on_connection(self._generation, False)
                    last_error = str(exc)
                finally:
                    with self._lock:
                        self._connected = False
                        self._vad_status = None
                        self._audio.clear()
                        self._queued_samples = 0
                        self._overloaded = False
                if not self._finishing:
                    await asyncio.sleep(2)
        finally:
            with self._lock:
                self._loop = None

    @staticmethod
    async def _check_session(socket):
        try:
            event = json.loads(await asyncio.wait_for(socket.recv(), timeout=3))
        except TimeoutError as exc:
            raise ConnectionError("No session.created from CrispASR. Check the /v1/realtime URL") from exc
        if not isinstance(event, dict) or event.get("type") != "session.created":
            raise ValueError("Expected session.created from the CrispASR /v1/realtime endpoint")
        if event.get("server_vad") is not True:
            raise ValueError("CrispASR server VAD is disabled. Start it with --vad -vm firered")
        if event.get("partial_transcription") is True:
            raise ValueError("CrispASR must use a commit-only ASR backend (partial transcription disabled)")

    async def _exchange(self, socket):
        self._sent_samples = 0
        self._samples_at_client_commit = 0
        self._speech_start = None
        self._server_commit_pending = False
        self._client_commit_pending = False
        self._probe_commits = True
        receiver = asyncio.create_task(self._receive(socket))
        sender = asyncio.create_task(self._send(socket))
        try:
            done, _ = await asyncio.wait((receiver, sender), return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                task.result()
        finally:
            receiver.cancel()
            sender.cancel()
            await asyncio.gather(receiver, sender, return_exceptions=True)

    async def _receive(self, socket):
        while True:
            event = json.loads(await socket.recv())
            if not isinstance(event, dict):
                raise ConnectionError("Invalid CrispASR Realtime event")
            event_type = event.get("type")
            if event_type == "input_audio_buffer.speech_started":
                self._speech_start = self._sent_samples
                with self._lock:
                    self._vad_status = "SPEECH"
            elif event_type == "input_audio_buffer.speech_stopped":
                self._speech_start = None
                with self._lock:
                    self._vad_status = "SILENCE"
                self._server_commit_pending = True
            elif event_type == "input_audio_buffer.vad_failed":
                raise ValueError("CrispASR server VAD failed. Check the FireRedVAD model and server log")
            elif event_type == "error":
                raise ValueError(f"CrispASR server error: {event.get('error')}")
            elif event_type == "conversation.item.input_audio_transcription.completed":
                if self._server_commit_pending:
                    self._server_commit_pending = False
                elif self._client_commit_pending:
                    self._client_commit_pending = False
                elif self._speech_start is not None:
                    # CrispASR's own turn cap can commit mid-speech without a stop event.
                    self._speech_start = self._sent_samples
                text = (event.get("transcript") or "").strip()
                if text:
                    self._engine.on_result(self._generation, text, event.get("processing_ms") or 0)
            else:
                continue  # Ignore all events other than the supported final ASR and VAD events.
            self._wake.set()

    def _limit_reached(self):
        return (
            self._speech_start is not None
            and self._sent_samples - self._speech_start >= self._engine.max_samples
        )

    async def _confirm_limit(self, socket):
        # A Pong arrives after CrispASR processes preceding appends. Give any
        # speech_stopped event a chance to win before a manual commit clears VAD.
        start = self._speech_start
        if self._probe_commits:
            pong = await socket.ping()
            try:
                await asyncio.wait_for(pong, timeout=0.25)
            except TimeoutError:
                self._probe_commits = False
                log.debug("CrispASR did not answer the commit probe in time")
        await asyncio.sleep(0)
        return self._speech_start == start and self._limit_reached()

    async def _send(self, socket):
        while True:
            self._wake.clear()
            with self._lock:
                if self._overloaded:
                    raise ConnectionError("Audio queue exceeded 12 seconds. Restarting the WebSocket session")
                finishing = self._finishing and not self._audio
            if self._server_commit_pending or self._client_commit_pending:
                await self._wake.wait()
                continue
            if self._limit_reached() and await self._confirm_limit(socket):
                log.debug("CrispASR max speech duration reached (%.2fs)",
                          (self._sent_samples - self._speech_start) / SAMPLE_RATE)
                await self._commit(socket)
                continue
            if self._server_commit_pending:
                continue  # The VAD may have stopped during the commit probe.
            if finishing:
                if self._sent_samples > self._samples_at_client_commit:
                    await self._commit(socket)
                    while self._client_commit_pending or self._server_commit_pending:
                        self._wake.clear()
                        await self._wake.wait()
                return
            with self._lock:
                chunk = self._audio.popleft() if self._audio else None
                if chunk is not None:
                    self._queued_samples -= len(chunk)
            if chunk is None:
                await self._wake.wait()
                continue
            pcm = (np.clip(chunk, -1.0, 1.0) * 32768).clip(-32768, 32767).astype("<i2")
            self._sent_samples += len(chunk)
            await socket.send(json.dumps({
                "type": "input_audio_buffer.append",
                "audio": base64.b64encode(pcm.tobytes()).decode("ascii"),
            }))
            await asyncio.sleep(0)

    async def _commit(self, socket):
        self._samples_at_client_commit = self._sent_samples
        self._speech_start = None
        self._client_commit_pending = True
        # A forced commit resets the server turn, not necessarily the actual speech.
        # Wait for a new VAD boundary rather than reporting a false speech stop.
        with self._lock:
            if self._vad_status == "SPEECH":
                self._vad_status = "WAITING"
        await socket.send(_COMMIT)

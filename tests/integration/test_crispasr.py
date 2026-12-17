import asyncio
import base64
import json
from contextlib import asynccontextmanager

import numpy as np
from websockets.asyncio.server import serve

from livetranslate.asr.crispasr import CrispASREngine

APPEND = "input_audio_buffer.append"
COMMIT = "input_audio_buffer.commit"
STARTED = "input_audio_buffer.speech_started"
STOPPED = "input_audio_buffer.speech_stopped"
COMPLETED = "conversation.item.input_audio_transcription.completed"


async def send_event(socket, event_type, **extra):
    await socket.send(json.dumps({"type": event_type, **extra}))


@asynccontextmanager
async def realtime_session(*, server_vad=True, partial_transcription=False):
    loop = asyncio.get_running_loop()
    server_socket = loop.create_future()
    messages = asyncio.Queue()
    results = asyncio.Queue()
    status = asyncio.Queue()

    async def handle(socket):
        await send_event(socket, "session.created", server_vad=server_vad,
                         partial_transcription=partial_transcription)
        server_socket.set_result(socket)
        async for message in socket:
            messages.put_nowait(json.loads(message))

    async with serve(handle, "127.0.0.1", 0) as server:
        port = server.sockets[0].getsockname()[1]
        engine = CrispASREngine(
            f"ws://127.0.0.1:{port}/v1/realtime", 8.0,
            lambda *result: loop.call_soon_threadsafe(results.put_nowait, result),
            lambda _, ready: loop.call_soon_threadsafe(status.put_nowait, ready),
        )
        engine.start(1)
        try:
            socket = await asyncio.wait_for(server_socket, 2)
            assert await asyncio.wait_for(status.get(), 2) is (server_vad and not partial_transcription)
            yield engine, socket, messages, results
        finally:
            await asyncio.to_thread(engine.shutdown)


def test_max_duration_applies_to_the_current_turn_without_more_audio():
    async def run():
        async with realtime_session() as (engine, socket, messages, results):
            audio = np.ones(1600, dtype=np.float32) * 0.5
            engine.feed_audio(audio)
            first = await asyncio.wait_for(messages.get(), 2)
            assert first["type"] == APPEND
            decoded = np.frombuffer(base64.b64decode(first["audio"]), dtype="<i2")
            assert np.all(decoded == 16384) and len(decoded) == len(audio)

            await send_event(socket, STARTED)
            for _ in range(4):
                engine.feed_audio(audio)
                assert (await asyncio.wait_for(messages.get(), 2))["type"] == APPEND
            engine.set_max_speech_duration(0.15)
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == COMMIT
            await send_event(socket, "conversation.item.input_audio_transcription.delta", delta="partial")
            # Only a completed ASR segment may be delivered to the application.
            await asyncio.sleep(0.05)
            assert results.empty()
            await send_event(socket, COMPLETED, transcript="はい", processing_ms=12)
            assert await asyncio.wait_for(results.get(), 2) == (1, "はい", 12)
            await asyncio.to_thread(engine.finish)
            assert messages.empty() and results.empty()

    asyncio.run(run())


def test_server_silence_wins_and_finish_drains_a_second_turn():
    async def run():
        async with realtime_session() as (engine, socket, messages, results):
            audio = np.ones(1600, dtype=np.float32)
            await send_event(socket, STARTED)
            engine.feed_audio(audio)
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == APPEND
            await send_event(socket, STOPPED)
            engine.set_max_speech_duration(0.01)
            await send_event(socket, COMPLETED, transcript="最初の文")
            assert await asyncio.wait_for(results.get(), 2) == (1, "最初の文", 0)
            assert messages.empty()

            engine.set_max_speech_duration(8)
            await send_event(socket, STARTED)
            engine.feed_audio(audio)
            engine.feed_audio(audio)
            finish = asyncio.create_task(asyncio.to_thread(engine.finish))
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == APPEND
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == APPEND
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == COMMIT
            await send_event(socket, COMPLETED, transcript="最後の文")
            await asyncio.wait_for(finish, 2)
            assert await asyncio.wait_for(results.get(), 2) == (1, "最後の文", 0)
            assert messages.empty()

    asyncio.run(run())


def test_audio_is_never_sent_without_server_vad():
    async def run():
        async with realtime_session(server_vad=False) as (engine, socket, messages, results):
            engine.feed_audio(np.ones(1600, dtype=np.float32))
            await asyncio.wait_for(socket.wait_closed(), 2)
            assert messages.empty() and results.empty()

    asyncio.run(run())


def test_partial_transcription_session_is_rejected():
    async def run():
        async with realtime_session(partial_transcription=True) as (engine, socket, messages, results):
            engine.feed_audio(np.ones(1600, dtype=np.float32))
            await asyncio.wait_for(socket.wait_closed(), 2)
            assert messages.empty() and results.empty()

    asyncio.run(run())


async def wait_for_vad_status(engine, expected):
    async def wait():
        while engine.vad_status != expected:
            await asyncio.sleep(0.01)
    await asyncio.wait_for(wait(), 2)


def test_vad_status_tracks_server_boundaries_and_disconnect():
    async def run():
        async with realtime_session() as (engine, socket, messages, results):
            assert engine.vad_status == "SILENCE"
            await send_event(socket, STARTED)
            await wait_for_vad_status(engine, "SPEECH")
            await send_event(socket, STOPPED)
            await wait_for_vad_status(engine, "SILENCE")
            await send_event(socket, COMPLETED, transcript="はい")
            assert await asyncio.wait_for(results.get(), 2) == (1, "はい", 0)
            assert engine.vad_status == "SILENCE"
            await send_event(socket, STARTED)
            await wait_for_vad_status(engine, "SPEECH")
            await socket.close()
            await wait_for_vad_status(engine, None)
            assert messages.empty()

    asyncio.run(run())


def test_vad_status_after_forced_commit_and_suspend():
    async def run():
        async with realtime_session() as (engine, socket, messages, results):
            await send_event(socket, STARTED)
            await wait_for_vad_status(engine, "SPEECH")
            engine.set_max_speech_duration(0.05)
            engine.feed_audio(np.ones(1600, dtype=np.float32))
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == APPEND
            assert (await asyncio.wait_for(messages.get(), 2))["type"] == COMMIT
            assert engine.vad_status == "WAITING"
            await send_event(socket, COMPLETED, transcript="はい")
            assert await asyncio.wait_for(results.get(), 2) == (1, "はい", 0)
            assert engine.vad_status == "WAITING"
            await send_event(socket, STARTED)
            await wait_for_vad_status(engine, "SPEECH")
            session = engine.suspend()
            assert engine.vad_status is None
            await asyncio.to_thread(session.thread.join, 2)
            assert not session.thread.is_alive()

    asyncio.run(run())

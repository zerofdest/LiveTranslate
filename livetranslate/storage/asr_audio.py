"""Local diagnostic exports of the float PCM actually sent to ASR."""
from datetime import datetime
import os
import struct
from tempfile import NamedTemporaryFile
from uuid import uuid4

from livetranslate.paths import ASR_AUDIO_DIR
from livetranslate.storage.atomic import atomic_text


def save_asr_audio(pcm, sample_rate, label, triggered_at, report):
    ASR_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.fromtimestamp(triggered_at).strftime("%Y%m%d-%H%M%S-%f")
    basename = f"{timestamp}_{label}_{uuid4().hex[:12]}"
    wav = ASR_AUDIO_DIR / f"{basename}.wav"
    log = ASR_AUDIO_DIR / f"{basename}.log"

    # RIFF WAVE format 3 stores IEEE float samples without clipping or rounding.
    samples = pcm.astype("<f4", copy=False)
    header = (
        struct.pack("<4sI4s", b"RIFF", 50 + samples.nbytes, b"WAVE")
        + struct.pack("<4sIHHIIHHH", b"fmt ", 18, 3, 1, sample_rate, sample_rate * 4, 4, 32, 0)
        + struct.pack("<4sII4sI", b"fact", 4, len(samples), b"data", samples.nbytes)
    )
    temporary = None
    log_ready = False
    try:
        with NamedTemporaryFile(dir=ASR_AUDIO_DIR, suffix=".tmp", delete=False) as file:
            temporary = file.name
            file.write(header)
            file.write(memoryview(samples).cast("B"))
        atomic_text(log, report + "\n")
        log_ready = True
        os.replace(temporary, wav)
    except OSError:
        if log_ready:
            log.unlink(missing_ok=True)
        raise
    finally:
        if temporary is not None and os.path.exists(temporary):
            os.unlink(temporary)

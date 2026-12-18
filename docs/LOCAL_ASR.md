# Local CrispASR ASR

This build replaces the ASR WebSocket transport with direct ctypes calls to
`crispasr.dll`. The translation API/gateway is unchanged.

- Default runtime directory: `CrispASR/` (or the configured CrispASR path).
  Place `crispasr.exe` (release/version check) and the matching `crispasr.dll`, `ggml.dll`, `ggml-base.dll`,
  `ggml-cpu.dll` and any GPU plugin/runtime dependencies required by that build
  there. Use the GPU-enabled v0.8.60 release. DLLs and models are not bundled.
- Set the existing ASR and VAD model directories in VAD / ASR settings.
  Use `ggml-silero-v6.3.0.bin`. ASR backend selection is automatic:
  cohere-transcribe-2 / nano → cohere_v2; haas-ja-v1.0 → haas.
- ASR uses 16 kHz mono float32 PCM, in memory. Auto calls the non-language
  transcription API; explicit source language uses the ISO code from i18n.
- Silero uses one 512-sample (32 ms) frame at a time, CPU only; the initial
  frame resets recurrent state, subsequent calls continue it. The Silero
  source waveform context is enabled.
- The previous frame's start is the speech start (clamped to stream start
  and the preceding emitted endpoint). The first frame strictly below
  neg_threshold contributes to the segment, and its end is the candidate
  endpoint. Elapsed silence is measured in audio samples from that frame's
  end. The candidate persists in the hysteresis band; >= threshold cancels
  it; confirmation is evaluated only below neg_threshold. No
  min_speech_duration, additional padding, max-speech forced cut, or
  periodic ASR. At stop, only confirmed segments are dispatched.
- ASR and VAD run in separate threads using one DLL and separate native
  contexts. ASR initializes first to register the necessary ggml backends;
  VAD then initializes, and capture is accepted once both are ready. GPU
  inference consumes confirmed segments in FIFO order while VAD continues.
  Pause, resume and audio-source changes reset the capture generation. A
  stale GPU model is closed before a new GPU model starts. Change DLL
  directories or update an in-use DLL after restarting the application.
- The settings version check uses the original `crispasr.exe --version`
  QProcess probe, including the original exact v0.8.60 release check and
  download/version status. The executable is not used for speech inference.
- Launching `_start.bat` retains the existing launcher for llama.cpp and
  starts the GUI, which applies saved settings before automatically starting
  the local ASR/VAD workers. On Confirm, changes to ASR/VAD startup fields
  (model, path, source language, or VAD parameters) use the exact same
  restart signal and exit-code-75 launcher loop as llama-server changes.
  Non-runtime settings do not force a restart. Tray source-language
  shortcuts save and use the same restart path.
- At actual ASR startup, a registered GPU device and the required DLL
  exports are still required. Check native diagnostics for GPU/backend
  selection.
- Old ASR URL, port and max-speech-duration settings are ignored/removed
  from the new settings panel. No ASR HTTP or WebSocket server.
  If maintaining a separate requirements.txt, remove websockets if it is
  only used by the retired ASR integration (not included in the input archive).

## Validation

`python -m unittest tests.integration.test_crispasr tests.unit.test_asr_shared_parameters tests.unit.test_crispasr_native -v`

These tests mock the native API; they verify byte/sample slicing, hysteresis,
independent workers, backend and language dispatch, GPU/CPU flags, and
native result freeing. Python syntax and localization YAML were also checked.
The actual Windows DLL, model files and GPU were not provided, so actual
native inference and Qt UI tests must be run on the target machine.

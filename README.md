# LiveTranslate — CrispASR Branch

**English** | [繁體中文](README.zh_hant.md) | [简体中文](README.zh.md) | [日本語](README.ja.md)

A real-time speech recognition and subtitle translation tool for Windows, powered by [CrispASR](https://github.com/CrispStrobe/CrispASR) and an OpenAI-compatible translation API.

Capture audio from live streams, videos, games, or voice chats, send it to an independently running ASR service, and display translations in an always-on-top subtitle window. No player modifications or virtual audio cables are required. Both speech recognition and translation can run locally.

![Windows](https://img.shields.io/badge/Platform-Windows-0078d4)
![Python](https://img.shields.io/badge/Python-3.11--3.14-blue)
![ASR](https://img.shields.io/badge/ASR-CrispASR-orange)
![License](https://img.shields.io/badge/License-MIT-green)

Based on [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) [shiwandehongbai/LiveTranslate](https://github.com/shiwandehongbai/LiveTranslate), this branch adds a lightweight CrispASR client.

CrispASR now provides direct integration with the latest [cohere-transcribe-2.0](https://huggingface.co/CohereLabs/cohere-transcribe-2.0) and [cohere-transcribe-2.0-nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) models.

## Why CrispASR?

[CrispASR](https://github.com/CrispStrobe/CrispASR)

One C++ binary, 148 backends — 71 of them TTS engines — plus multilingual text translation, zero Python dependencies.

- **No PyTorch required for the CrispASR client.** A fresh installation requires only the dependencies listed in `requirements.txt`, substantially reducing download size. The total download size, including CrispASR but excluding models, is under 1 GB.
- **Independent ASR inference service.** CrispASR handles model loading, CPU/GPU inference, and voice activity detection (VAD), while LiveTranslate focuses on audio capture, translation, and subtitle rendering. The main application does not need to wait for local ASR model weights to load.
- **Extensive ASR backend support.** Choose from over 40 compatible CrispASR speech recognition backends, including Cohere, Phonon, Whisper, and Parakeet. Any backend supporting Realtime WebSocket, Server VAD, and commit-only recognition is compatible.
- **Server-side segmentation.** FireRedVAD detects speech onset and offset. During continuous speech, LiveTranslate can proactively send a commit based on a configurable maximum speech duration.
- **Trade-off:** Greater configurability comes at the cost of a less plug-and-play experience.

## Features

![LiveTranslate](docs/screenshot/zh.png)

- Windows WASAPI loopback capture from the default or a selected output device, with microphone mixing and microphone-only modes.
- Customizable transparent subtitle overlay and standalone subtitle window, with options for source text, translations, always-on-top behavior, and mouse click-through.
- Independent translation model settings: source-only conversation history, JSON output, prompt templates, provider-specific thinking mode controls, and advanced API parameters.
- Continuous saving of timestamped transcripts (source, translated, and bilingual), history export, and built-in translation benchmarking.
- Application interface available in English, Simplified Chinese, Traditional Chinese, and Japanese.

## Architecture

```text
Windows audio / optional microphone
        │  16 kHz PCM, WebSocket
        ▼
CrispASR Realtime API
        ├─ FireRedVAD (speech onset/offset detection)
        └─ ASR model (commit-only recognition)
        │  Final recognition results
        ▼
LiveTranslate ──── OpenAI-compatible translation API
        │                    │
        └────────── Source text and translations
                             │
                  Overlay / standalone subtitles / transcripts
```

Audio is continuously captured and transmitted over WebSocket as Base64-encoded, signed 16-bit little-endian PCM. Only final recognition events enter the translation pipeline. CrispASR can run on the same computer or a reachable, trusted host.

## System Requirements

| Component | Requirement |
| --- | --- |
| Operating system | Windows 10/11 |
| Python | 3.11–3.14; the installer can offer Python 3.12 installation via winget |
| ASR service | A CrispASR version supporting Realtime WebSocket, Server VAD, and a compatible commit-only ASR backend |
| Models | Compatible ASR GGUF and FireRedVAD models |
| Translation | Local or remote OpenAI-compatible API |
| GPU | No GPU required for the client; inference hardware and runtime requirements depend on the ASR and translation services |

## Quick Start

### 1. Install LiveTranslate

Obtain the source code for this branch, open the project directory, and run `install.bat`.

The installer detects Python, creates or reuses `.venv`, installs the lightweight client dependencies, and writes an installation completion marker. CrispASR mode skips GPU detection and PyTorch installation, but does not install CrispASR or its models for you.

<details>
<summary>Install using PowerShell</summary>

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Mode crispasr
```

Use `install.bat` or the installer above rather than running `pip install` alone, because `start.bat` checks the installation completion marker.

</details>

### 2. Download CrispASR and Models

Download the appropriate executable and GGUF models (including FireRedVAD) from [CrispASR Releases](https://github.com/CrispStrobe/CrispASR/releases/latest). Many converted models are available on [CrispStrobe's Hugging Face page](https://huggingface.co/cstr).

| ASR model | Parameters | Notes |
| --- | ---: | --- |
| [Haas-ja-v1.0](https://huggingface.co/cstr/Haas-ja-v1.0-GGUF) | 0.6B | Top recommendation for low-latency Japanese recognition (30–200 ms, usually under 100 ms) |
| [Cohere Transcribe 2.0 Nano](https://huggingface.co/cstr/cohere-transcribe-2.0-nano-GGUF) | 0.5B | Top recommendation for low-latency multilingual recognition outside Japanese |
| [Cohere Transcribe 2](https://huggingface.co/cstr/cohere-transcribe-2.0-GGUF) | 2B | Top recommendation for multilingual accuracy at moderate to high latency (100–400 ms, primarily around 100–200 ms; latency varies for longer utterances) |

Prefer Q8 quantization.

### 3. Start the ASR Service

The following PowerShell example uses Haas-ja for Japanese recognition. Replace the executable and model paths with your actual paths:

```powershell
& "C:\CrispASR\crispasr.exe" --server --backend haas -m "C:\CrispASR\models\haas-ja-v1.0-q8_0.gguf" --vad --vad-model "C:\CrispASR\models\firered-vad.gguf" -vt 0.6 -vsd 300 --port 8080 --ws-port 8081
```

For a multilingual example using `--backend cohere_v2`, see [`_start.multi.bat`](_start.multi.bat). Make sure your CrispASR version supports the selected backend and launch arguments.

| Argument | Purpose |
| --- | --- |
| `--vad --vad-model ...` | Enable server-side FireRedVAD |
| `-vt 0.6` | Speech detection threshold; increase for frequent false positives, decrease for missed speech |
| `-vsd 300` | Minimum silence duration (ms); increase if segmentation is premature, decrease for faster segmentation |
| `--port 8080` | HTTP service port in this example |
| `--ws-port 8081` | Base WebSocket port; the Realtime endpoint uses **8082** |

### 4. Launch LiveTranslate and Connect

Run `start.bat` to connect to CrispASR. On first launch, LiveTranslate prompts you to configure the translation API.

Verify the following under **Settings → VAD / ASR**:

| Field | Value |
| --- | --- |
| WebSocket URL | `ws://127.0.0.1:8082/v1/realtime` |
| Max speech | `8.0 s` (default) |

> With this launch configuration, the Realtime API port is `--ws-port + 1`. Use `/v1/realtime`; do not enter the HTTP endpoint or port 8081.

Select the system default or a specific audio output device (or disable system audio and use the microphone alone), the source Source Language, and the translation target. Start or resume capture as needed. The ASR status indicates whether it is connecting, connected (FireRedVAD), or disconnected.

### 5. Configure the Translation API

Under **Settings → Translation**, add or edit a model configuration and select it as the active model.

| Field | Example |
| --- | --- |
| API Base | `http://127.0.0.1:1234/v1` |
| API Key | The service's API key (for local services, use a placeholder accepted by the service) |
| Model | Model ID provided by the translation service |
| Proxy | `none`, `system`, or a custom proxy URL |

The translation service must be started separately.

Recommended locally deployed translation models:

- [plamo-3-translate-2b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-2b-GGUF/blob/main/plamo-3-translate-2b-Q4_K_M.gguf) — The go-to choice for translation between Japanese and other languages, and also recommended for English-to-Chinese translation. Other translation scenarios have not been tested. Support for European languages is known to be relatively weak.
- [plamo-3-translate-0.8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-0.8b-GGUF/resolve/main/plamo-3-translate-0.8b-Q4_K_M.gguf?download=true) — Smaller PLaMo 3 option with the same local configuration defaults as 2B.
- [plamo-3-translate-8b-Q4_K_M](https://huggingface.co/pfnet/plamo-3-translate-8b-GGUF/resolve/main/plamo-3-translate-8b-Q4_K_M.gguf?download=true) — Larger PLaMo 3 option with the same local configuration defaults as 2B.
- [Hy-MT3-1.8B-Q8_0](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/blob/main/Hy-MT3-1.8B-Q8_0.gguf) — Use as a complementary model for languages where PLaMo-3 performs poorly.
- [Hy-MT3-1.8B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-1.8B-GGUF/resolve/main/Hy-MT3-1.8B-Q4_K_M.gguf?download=true)
- [Hy-MT3-7B-Q8_0](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q8_0.gguf?download=true)
- [Hy-MT3-7B-Q4_K_M](https://huggingface.co/tencent/Hy-MT3-7B-GGUF/resolve/main/Hy-MT3-7B-Q4_K_M.gguf?download=true)

All four Hy-MT3 variants use the same prompt profile and default sampling options. Q8_0 and Q4_K_M of the same size share saved sampling settings; 1.8B and 7B have independent settings.

Use an inference service or adapter that provides a compatible Chat Completions API and follows the model's prompt format.

**Privacy and security:** Restrict local inference endpoints to trusted networks. Remote ASR sends audio, while remote translation sends text and the configured context. Replace example API keys and never expose real keys in configuration files or source code.

### One-Click Launch (Recommended)

[`_start.ja.bat`](_start.ja.bat) and [`_start.multi.bat`](_start.multi.bat) are example Windows Terminal launch scripts for Japanese and multilingual configurations. They start LiveTranslate, CrispASR, and an external translation adapter in separate tabs. Before use, customize the executable paths, model files, and translation launch commands. Windows Terminal and the external translation adapter referenced by the scripts are not bundled with this project. Alternatively, start each service manually.

## Speech Segmentation and Recognition

CrispASR handles speech detection and silence-based segmentation on the server.

**Max speech (maximum speech duration):** Configurable under `Settings → VAD / ASR → Timing`, with a default of `8.0 s` and a range of `2.0–30.0 s`. It can be changed while the application is running by pressing Confirm in Settings. Closing Settings without Confirm discards all pending settings changes. After receiving a `speech_started` event, the client calculates the current speech segment duration from the amount of audio sent. If a natural speech ending is detected first, the server commits the segment. If speech continues until the limit is reached, LiveTranslate proactively sends `input_audio_buffer.commit`. This setting controls segmentation, not guaranteed end-to-end latency.

**Commit-only ASR:** The client requires `server_vad: true` in the `session.created` event and rejects `partial_transcription: true`. It processes only `conversation.item.input_audio_transcription.completed` and ignores incremental text events. Only completed ASR segments are translated. The complete translation is displayed after the request returns.

**Source language:** The source language selected in the overlay is only a translation hint. It is neither sent to CrispASR nor used to filter ASR results. The recognition language must be controlled through server or model settings. The client does not read language labels detected by the server. If the selected source and target languages are identical, translation may be skipped.

## Subtitle Display Duration

The standalone subtitle window dynamically determines the minimum display duration based on translation length, preventing subtitles from switching too quickly when recognition and translation results arrive in rapid succession.

Default settings:

| Translation length | Minimum display duration |
| --- | ---: |
| Short (fewer than 5 characters) | 500 ms |
| Medium (5–29 characters) | 2000 ms |
| Long (30 characters or more) | 4500 ms |

- **Length calculation:** Uses the longest enabled translation line, including spaces and punctuation, rather than the source text length.
- **Delayed switching:** The next subtitle is delayed until the current subtitle reaches its minimum display duration.
- **Backlog prevention:** If new subtitles arrive during the waiting period, the latest subtitle replaces the pending one instead of accumulating a queue and increasing latency.
- **Auto-hide:** By default, subtitles automatically hide 5 seconds after the last update, with a 300 ms fade-out. Set the duration to 0 to disable auto-hide.
- **Customization:** The two translation-length thresholds, three minimum display durations, auto-hide duration, and animation effects can be adjusted in the **subtitle settings in the control panel**.

The minimum display duration only limits subtitle switching; it does not block ASR or translation. Skipped subtitles are not removed from transcript history. If the auto-hide duration is shorter than the minimum display duration, subtitles may still hide early.

## Audio Capture and Subtitle Output

- **System audio:** Select the system default or a specific output device under `Settings → VAD / ASR → Audio`. WASAPI loopback captures the mixed audio from that device.
- **Microphone:** Independently select the system default or a specific input device and mix it with system audio. For microphone-only capture, set Audio to Disabled and enable the microphone.
- **Audio source switching:** Audio devices can be switched while running. Pending audio from the previous source is cleared when switching.
- **Transcripts:** When enabled (the default), timestamped text is continuously written to three files under `data/transcripts/`. Configure continuous saving on the Transcripts page, adjust styles in subtitle settings, and export history from the overlay or system tray menu.

> When upgrading from an older version, verify your audio device settings again. Unsupported legacy audio source identifiers may fall back to another WASAPI loopback device. Do not start capture before confirming the audio source.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| Virtual environment missing or installation incomplete | Run `install.bat`. |
| CrispASR remains disconnected | Start the server and verify the host, Realtime port, and `/v1/realtime` path. |
| Server VAD disabled or detection fails | Enable `--vad` and check the FireRedVAD model path and server logs. |
| Partial transcription rejected | Select a compatible commit-only backend or server configuration. |
| Segmentation too frequent or too slow | Adjust `-vt`, `-vsd`, and `Max speech`, and observe ASR and translation latency separately. |
| Source text appears but translation fails | Check the translation API, API key, model ID, prompt, and token budget. |
| Incorrect recognition language | Check server or model language settings. The overlay's source language does not constrain CrispASR recognition. |
| Slow inference causes audio loss or reconnection | Check server logs and model speed. The client reconnects when the pending audio queue exceeds 12 seconds. Buffered audio may be discarded during connection failures. |

## Documentation and Development

- [Project layout and upgrade guide](docs/project_structure.md).
- Original changelogs: [English](livetranslate/resources/changelog/en.md) · [中文](livetranslate/resources/changelog/zh.md)
- Main modules: `livetranslate/asr/crispasr.py` (WebSocket client), `livetranslate/audio/capture.py` (WASAPI), `livetranslate/pipeline/controller.py` (pipeline), `livetranslate/translation/translator.py` (translation), `livetranslate/ui/overlay.py` / `livetranslate/ui/subtitle_window.py` (subtitle interfaces), and `livetranslate/storage/transcripts.py` (continuous saving).

After installing the client dependencies and pytest, run the CrispASR regression tests:

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest tests/integration/test_crispasr.py
```

## Acknowledgments

- [TheDeathDragon/LiveTranslate](https://github.com/TheDeathDragon/LiveTranslate) — Original project (MIT).
- [CrispASR](https://github.com/CrispStrobe/CrispASR) — ASR and VAD inference framework (MIT).

## License

LiveTranslate is licensed under the [MIT License](LICENSE).

The optional third-party downloads are subject to their respective licenses: CrispASR and Silero VAD v6.3 (MIT); Hy-MT3, Cohere Transcribe 2, Cohere Transcribe 2 Nano and Haas-ja-v1.0 (Apache-2.0); and PLaMo 3 Translate (PLaMo Community License, with separate commercial-use conditions).

See [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt) for upstream attribution, model sources and license details. LiveTranslate's MIT license does not replace the licenses or terms of third-party components.

# Install and configure LiveTranslate on Windows

## Custom configuration

### CrispASR and speech models

1. Download a Windows x64 package from CrispASR v0.8.62 or use **Download Update** in Settings. Keep the executable, shared libraries and backend DLLs from the same build together. Point **Settings → VAD / ASR → CrispASR Path** to the folder that contains `crispasr.exe`, `crispasr.dll`, `ggml.dll`, `ggml-base.dll`, and `ggml-cpu.dll`. LiveTranslate uses the executable for version checks and loads the DLL for inference.
2. Choose an **ASR Model** and the folder for its pinned model file. The model menu offers Cohere Transcribe 2 and Nano for multilingual speech and Haas-ja v1.5 for Japanese. Under **Default ASR models**, set the preferred model for **Japanese** and **Other languages (incl. Auto)**. These preferences are used when changing the source language.
3. Set **VAD Model Path** to the folder containing both VAD weights. Use **Download** for the selected ASR model and the VAD pair or place the exact catalog files in the configured folders. The built-in downloader checks the SHA-256 digests, and Settings checks the selected weights before saving. [Speech and VAD file catalog](../livetranslate/asr/local_settings.py)

| File | Purpose |
| --- | --- |
| `cohere-transcribe-2-q8_0.gguf` | Multilingual Cohere Transcribe 2 |
| `cohere-transcribe-2-nano-q8_0.gguf` | Smaller multilingual Cohere Transcribe 2 Nano |
| `haas-ja-v1.5-q8_0.gguf` | Japanese speech recognition |
| `ggml-silero-v6.3.0.bin` | Silero half of the fixed VAD pair |
| `euphon-vad-r-q8_0.gguf` | Euphon VAD-R half of the fixed VAD pair |

Choose the CrispASR v0.8.62 package for your hardware.

| Runtime family | When to choose it |
| --- | --- |
| `cuda13` | NVIDIA Turing or newer, with a driver and runtime that support the CUDA 13 build. |
| `cuda` | Standard CUDA 12.8 package for compatible NVIDIA GPUs, including Pascal, Volta and Blackwell. Use this family for older NVIDIA GPUs that CUDA 13 does not support. |
| `cuda126` | Legacy CUDA 12.6 alternative where available for supported older NVIDIA hardware through Hopper. For Blackwell, use a build with native Blackwell support. |
| `vulkan` | AMD, Intel, or NVIDIA hardware with a compatible Vulkan compute driver. |
| `cpu` | CPU inference on hardware with AVX2 and FMA. |
| `cpu-legacy` | Older CPUs without the instruction set required by the standard build. |

Prefer a self-contained CUDA package. The `-non-cuda` suffix leaves out NVIDIA runtime DLLs and requires the exact matching runtime libraries. If building CrispASR from source, enable shared libraries. The upstream Windows guide gives `build-windows.bat -DBUILD_SHARED_LIBS=ON` as the native-library starting point. Confirm that the resulting folder contains the executable and shared DLLs listed above. [CrispASR Windows packages and build instructions](https://crispstrobe.github.io/CrispASR/docs/install.html#windows-convenience-scripts) · [CrispASR CUDA compatibility notes](https://crispstrobe.github.io/CrispASR/docs/troubleshooting.html)

### Managed local translation

1. In **Settings → Translation**, choose **llama.cpp Local**. Point **llama.cpp Path** at the folder containing `llama.exe`, `llama-server.exe`, and their supporting libraries.
2. Choose a Windows x64 binary archive. The catalog pins b13141. Use `cuda-13.5-x64` or `cuda-12.4-x64` for a matching NVIDIA environment, `vulkan-x64` with a compatible Vulkan driver, or `cpu-x64` for CPU translation. Additional upstream package variants are hardware-specific. [Pinned llama.cpp release](https://github.com/ggml-org/llama.cpp/releases/tag/b13141) · [Exact b13141 asset list and attestations](https://github.com/ggml-org/llama.cpp/attestations/79189736)
3. For CUDA, add the matching `cudart-llama-bin-win-cuda-13.5-x64.zip` or `cudart-llama-bin-win-cuda-12.4-x64.zip` contents beside `llama-server.exe` if the runtime DLLs are unavailable. Upstream publishes these DLLs separately. Quick Setup installs the main llama.cpp archive.
4. Select **Model** and **Model Path**. Use the model's **Download** button if its GGUF is missing or differs from the catalog.
5. Click **Confirm** and wait for the managed restart and model loading. Start with the provided context and sampling defaults. Verify translation by selecting two distinct languages and speaking a short sentence.

| Model family | Catalog variants |
| --- | --- |
| PLaMo 3 Translate | 0.8B, 2B and 8B, all Q4_K_M |
| Hy-MT3 | 1.8B and 7B, each in Q4_K_M and Q8_0 |

The default directories relative to the application folder are `CrispASR/`, `llama.cpp/` and `models/`. Separate model paths can be set for ASR, VAD and translation. Committed settings live at `data/user_settings.json`. [Default settings](../livetranslate/config/defaults.py) · [Translation asset catalog](../livetranslate/translation/local/catalog.py)

### External translation API

1. In **Settings → Translation**, choose **OpenAI-compatible API** and add a model configuration.
2. Supply a display name, the server's model ID, its API key if required, and the API base URL. For a service at `http://127.0.0.1:1234/v1/chat/completions`, enter `http://127.0.0.1:1234/v1`. LiveTranslate appends `chat/completions` to the base.
3. Confirm the model dialog, select it as the active model and click **Confirm** in Settings. The API backend still uses the configured local CrispASR runtime for speech recognition. The external service receives the source text and any enabled source history.

`--parallel 4`**&#x20;is recommended when using an external translation API or the YouTube Live Chat Flusher.**
## Translate existing YouTube live chat with Flusher

1. Start LiveTranslate with a managed local translation model. Set the source and target languages in LiveTranslate. Choose the language pair here because the gateway uses the committed settings for external requests.
2. Copy the full **Chat Completions URL** in **Settings → Translation**. PLaMo uses the configured gateway port, `9999` by default. Hy-MT3 uses a separate gateway assigned on each launch, so copy the shown URL after a restart. The configured Hy-MT3 port is for its raw llama-server.
3. In YoutubeLiveChatFlusher, enable translation. Choose **POST** and **OpenAI-compatible API**, paste the copied full URL, use `flusher` as the API key, and select **OpenAI** response style. Enter the local model's filename if the extension requires a model name.
4. Open a YouTube livestream with chat and verify that a message in the configured source language is translated. The endpoint translates the text provided by the browser extension directly. [Flusher release with OpenAI-compatible settings](https://github.com/ys-j/YoutubeLiveChatFlusher/releases/tag/v0.15.5)

For other OpenAI-compatible clients, use the gateway URL ending in `/v1` as the base URL, or the full `/v1/chat/completions` URL when the client asks for an endpoint. Model discovery is available at `/v1/models`. The gateway offers a translation service for the configured model and language pair.

## Add subtitles to OBS

1. In **Settings → Subtitle → OBS Browser Source**, enable **Enable OBS subtitles** and confirm. Copy the active URL, which defaults to `http://127.0.0.1:8765/`.
2. On the same PC, add a **Browser** source in OBS and paste the URL. Start with a width of `1920` and a height of `300`. Leave **Shutdown source when not visible** and **Refresh browser source when scene becomes active** unchecked.
3. Speak or play audio and verify that the caption appears in the OBS preview. If OBS loaded the page before LiveTranslate started, refresh the source once. If a requested port is occupied, choose a free one or free it and click **Retry**, then use the active URL. [OBS Browser Source guide](https://obsproject.com/kb/browser-source)

The OBS output works with the standalone desktop subtitle window disabled. OBS composites the caption into the scene and sends it through OBS's usual streaming or recording controls.

## Run from source

Use Windows x64 with PowerShell, x64 CPython 3.11–3.14, Node.js 22.12 or newer with npm, Rust stable targeting `x86_64-pc-windows-msvc`, and Visual Studio C++ Build Tools with the Windows SDK. The WebView2 and Windows Terminal requirements also apply. Run these commands from the project root.

```powershell
.\install.bat
.\build_ui.bat
.\_start.bat
```

`install.bat` installs Python dependencies into `.venv`. `build_ui.bat` builds and tests the Vue frontend, builds the Tauri executable, and copies it into `tools`. `_start.bat` launches LiveTranslate with the virtual environment. [Installer](../scripts/install.ps1) · [UI build script](../build_ui.bat)

To create the portable distribution from a complete build tree, run `.\build_release.bat`. It packages the app with PyInstaller, runs `LiveTranslate.exe --check-bundle`, and produces `Livetranslate-Windows-x64.zip` in the project root. The builder requires `tools/WebView2Loader.dll` and `THIRD-PARTY-NOTICES.txt`. Supply those files from the complete project tree when building from a source-only snapshot that omits them. [Release builder](../scripts/build_release.ps1) · [PyInstaller specification](../LiveTranslate.spec)

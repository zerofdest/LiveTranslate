# Settings reference

Open **Settings** from the desktop overlay or the Windows tray. Select **Confirm** to apply your draft. The app validates the required runtime and model folders and offers downloads if files are missing. A change to the UI language, a local ASR runtime or model, or the generated `llama-server` command requires the managed app to restart. Capture devices, VAD parameters, language selections that keep the same ASR model, and subtitle settings can be applied in the running app.

Settings are stored in `data/user_settings.json`. Paths can be absolute or relative to the installation directory. Leaving a runtime or model path blank uses its default folder. The tables give defaults for a fresh configuration before the setup wizard selects models for your hardware. Saved choices take precedence. [Settings defaults](../livetranslate/config/defaults.py) · [Commit validation](../livetranslate/config/service.py)

## VAD / ASR

### Audio and languages

| Setting | Default | What it controls |
| --- | --- | --- |
| **Audio** | System Default | Captures playback from a Windows output device with loopback. Select a named device to follow that output, or **Disabled (Mic Only)** to omit desktop audio. |
| **Mic** | Disabled | Adds the named input or **System Default** microphone. With both inputs enabled, the app mixes them before recognition. Use the refresh button after connecting a new device. |
| **UI Language** | System locale, with English fallback | Changes the app interface among English, Japanese, Simplified Chinese and Traditional Chinese. |
| **UI Font** | Segoe UI | Changes the interface typeface. Subtitle and overlay text have their own font fields. |
| **Default ASR models** | Japanese → `haas-ja-v1.5`<br>Other languages (incl. Auto) → `cohere-transcribe-2` | Sets the preferred model for each group when you change **Source Language**. A model change loads a new model through the launcher. If the asset is missing, the app offers to download it. |
| **Source Language** | Auto Detect | Available from the overlay and tray. Set a language explicitly for known single-language audio, such as Japanese for Haas-ja. Haas-ja accepts Japanese only. |
| **Target Language** | English | Available from the overlay and tray. Sets the primary subtitle language and the local translation endpoint’s primary target. The list depends on the translation model. When the recognized source already matches the target, the app reuses the recognized text. A Chinese source (`zh`) also matches `zh-hans` and `zh-hant`. |

Both sources use the same recognition stream. Turning both off leaves the pipeline without audio. [Audio capture](../livetranslate/audio/capture.py) · [Source switching](../livetranslate/desktop/runtime.py) · [Language catalogs](../livetranslate/config/languages.py)

### Runtime and models

| Setting | Default | What it controls |
| --- | --- | --- |
| **CrispASR Path** | `CrispASR/` | Runtime directory containing `crispasr.exe` for the version check and `crispasr.dll` with its dependencies for in-process inference. **Download Update** offers the pinned Windows packages. |
| **ASR Model** | `cohere-transcribe-2` | Selects the active recognizer. Cohere Transcribe 2 has standard and Nano variants. Haas-ja v1.5 is the Japanese-specific option. The direct **ASR Model** selection and the preferred models for language changes are separate controls. |
| **Model Path** | `models/` | Directory containing the selected ASR GGUF. **Download** fetches the correct filename and checks its SHA-256. |
| **VAD Model** | `silero+euphon` | Fixed voice activity detector pair. |
| **VAD Model Path** | `models/` | Directory containing both `ggml-silero-v6.3.0.bin` and `euphon-vad-r-q8_0.gguf`. |

See [the README](../README.md) for runtime package selection. [ASR and VAD asset catalog](../livetranslate/asr/local_settings.py)

### Segmentation and timing

| Setting | Periodic defaults | Endpoint defaults | What it controls |
| --- | --- | --- | --- |
| **Periodic ASR with punctuation splits** | On | Off | Runs inference while speech continues and uses usable word-end timestamps to advance at sentence punctuation. With the box cleared, recognition waits for a VAD endpoint or a forced length cut. |
| **Max speech** | 10 s | 5 s | Caps the time before forced inference. In Periodic mode, a successful punctuation cut moves this deadline to the start of the remaining audio. |
| **Periodic ASR interval** | 2000 ms | — | Schedules subsequent checks after the fixed first check at 2 s. It uses 20 ms steps, from 20 ms up to half of **Max speech** rounded down to the grid. A shorter interval rechecks hypotheses sooner and increases inference load. |
| `--vad-min-silence-duration-ms` | 1000 ms | 250 ms | Sets the wait after a VAD end candidate. The next frame below `neg_threshold` confirms the end once that wait has elapsed. A frame at or above `vad-threshold` cancels the candidate. Lower values can split on brief pauses. |
| `--vad-min-speech-duration-ms` | 320 ms | 320 ms | Discards short segments at silence and forced endpoints. It is measured against the segment or round length. |
| `--vad-threshold` | 0.50 | 0.50 | Probability at or above which VAD starts a speech round or cancels a pending end. Increasing it makes speech harder to open or resume. |
| `--neg_threshold` | 0.35 | 0.35 | Probability below which VAD proposes an end and can confirm an existing end. Increasing it makes more quiet frames eligible as endpoints. The thresholds must satisfy `0 ≤ neg_threshold ≤ vad-threshold ≤ 1`. |

**Max speech** and **minimum silence** have separate saved values for the two modes. **Minimum speech** and both probability thresholds are shared. The first periodic check can be preempted by a confirmed endpoint or the maximum speech cap. Use the VAD monitor and logs to see trigger times and recognize when a low interval is producing a backlog. [Detector and ASR worker](../livetranslate/asr/crispasr.py) · [Architecture](ARCHITECTURE.md)

## Translation

| Setting | Default | What it controls |
| --- | --- | --- |
| **Translation Backend** | llama.cpp Local | Launches a supported local GGUF through the managed runtime. Choose **OpenAI-compatible API** to send translation requests to an existing local or remote endpoint. |
| **Translation API Timeout** | 5 s | HTTP phase timeout for translation, adjustable from 1 to 60 s. The connection timeout is fixed at 5 s. |
| **Glossary Path** | Empty | Optional UTF-8 terminology file for managed PLaMo 3 and Hy-MT3. Enter `source,target` once per line, with exactly one comma. Blank lines and lines starting with `#` are ignored. After changing the file, open Settings and confirm to rebuild the glossary index. |

For example, `細胞膜,cell membrane` supplies a terminology preference when the Japanese term occurs. The local gateway injects matched entries into the model prompt. Generic OpenAI-compatible profiles use their own prompt settings. [Glossary parser and matching](../livetranslate/translation/glossary.py)

### llama.cpp Local

| Setting | Default | What it controls |
| --- | --- | --- |
| **llama.cpp Path** | `llama.cpp/` | Runtime directory with `llama.exe` for checking the build and `llama-server.exe` for serving the model. Keep the package’s DLLs in the same extracted layout. |
| **Local Model** | PLaMo 3 Translate 2B Q4_K_M | Choose among the PLaMo 3 Translate 0.8B, 2B and 8B Q4_K_M files, or Hy-MT3 1.8B and 7B in Q4_K_M or Q8_0. Each entry expects its catalog filename. |
| **Model Path** | `models/` | Directory that holds the selected translation GGUF. |
| **Context** | 3 | Number of recent raw ASR source segments available to live caption translation. `0` disables that history. Larger values give the model more background at the cost of prompt tokens. External Chat Completions requests use the submitted text and the configured prompt and glossary, without the app’s ASR history. |
| `--ctx-size` | 768 tokens | Size of the server context budget. The current source, prompt, glossary, recent source history and generated translation consume tokens. `0` lets llama.cpp use the model’s context size. |
| `--n-predict` | 384 tokens | Maximum generated tokens per translation with a positive value. Increase it if translations report a length limit or end mid-sentence. Negative values are passed through as llama.cpp generation limits. |
| `--parallel` | 1 | Number of server slots for concurrent sequences. More slots can serve simultaneous requests but must share the available context and compute. |
| `--port` | 9999 | For PLaMo 3, the public loopback Chat Completions gateway port. For Hy-MT3, the raw llama-server port. Hy-MT3 gets a separate gateway port from the OS, which may change on restart. Use the Chat Completions URL shown in this panel. |
| `--cache-ram` | 0 | RAM budget in MiB for llama.cpp’s prompt cache. `0` disables this RAM cache and `-1` allows an unlimited cache budget. Use **Context** to change how many prior source segments the app includes. |

#### Local sampling

| Setting | PLaMo 3 | Hy-MT3 | What it controls |
| --- | --- | --- | --- |
| `temperature` | 0 | 0.7 | Changes sampling randomness. `0` selects greedy generation. |
| `top_p` | Runtime default | 0.6 | Keeps the smallest token set reaching the configured cumulative probability. |
| `top_k` | Runtime default | 20 | Limits sampling to the highest-scoring tokens. |
| `min_p` | Runtime default | 0 | Drops tokens based on their probability relative to the strongest candidate. `0` disables this filter. |
| `repeat_penalty` | Runtime default | 1.05 | Reduces the likelihood of repeated tokens when set above `1`. |
| `--no-prefill-assistant` | On | Off | Passes this llama.cpp flag to disable automatic assistant prefill when processing a chat template. Keep the profile default unless you are testing a template change. |

Uncheck a sampling override to omit its flag. Hy-MT3 sampling settings are shared across quantizations of the same parameter count. Each PLaMo model has its own sampling settings. [Server arguments](../livetranslate/translation/local/config.py) · [Model catalog](../livetranslate/translation/local/catalog.py)

### OpenAI-compatible API

Add, edit, duplicate, or remove saved profiles under **OpenAI-compatible Configurations**. The radio selection sets the active profile.

| Setting | What it controls |
| --- | --- |
| **Display Name** | Name in the profile picker and tray. |
| **Model** | Exact identifier the provider accepts in its request body. |
| **API Base** | Provider API prefix, for example `http://127.0.0.1:1234/v1`. The desktop client appends `/chat/completions`. |
| **API Key** | Bearer credential expected by the provider. Saved with the rest of the profile in the local settings file. |
| **Proxy / Proxy URL** | **No Proxy** connects directly. **System Proxy** honors the proxy environment used by HTTPX. **Custom Proxy** takes an explicit `http`, `https`, `socks5` or `socks5h` URL. |
| **Input / Output price** | Optional estimated cost per million tokens. Enter both prices in the same currency. The estimate uses reported token usage, including extra targets and counted retries. |
| **Context** | Number of previous raw source segments available to primary translation, from 0 to 20. Defaults to 0. |
| **Structured Output (JSON mode)** | Requests strict `json_schema` output with one string field, `t`. Enable it if the API supports structured output with that schema. |
| **Disable thinking** | Selects the provider field used to suppress reasoning. **Auto** infers from the endpoint and model ID. **DeepSeek**, **Qwen**, **vLLM** and **OpenAI** send their designated fields. **Off** omits an app-generated thinking field. |

Advanced overrides apply per profile when checked. The app’s starting temperature is `0.3` and its starting output limit is `256` tokens. It omits optional sampling/penalty/seed fields unless overridden. For recognized OpenAI and Azure OpenAI hosts, the output limit is sent as `max_completion_tokens`.

| Override | What it controls |
| --- | --- |
| `temperature` | Higher values broaden token sampling. |
| `top_p` | Caps token sampling by cumulative probability. |
| `max_tokens` | Sets the generated token budget. A thinking model may spend part of that budget on reasoning. |
| `frequency_penalty` | Penalizes tokens according to how often they have appeared. |
| `presence_penalty` | Penalizes tokens once they have appeared. |
| `seed` | Supplies a sampling seed where the provider supports it. |
| `extra_body` | Merges a JSON object of provider-specific request fields after the other options. `messages`, `stream`, and `stream_options` are reserved. |

[API transport and request body](../livetranslate/translation/translator.py) · [API validation](../livetranslate/translation/configuration.py)

### Prompt settings

| Profile | How the prompt is used |
| --- | --- |
| **OpenAI** | Translation instruction supporting `{source_lang}` and `{target_lang}`. The built-in presets cover normal chat, esports, anime/movies and identity verification. |
| **PLaMo 3** | Optional background description in the PFML3 `context` block. It is empty by default. |
| **Hy-MT3** | Translation instruction in the model prompt. It supports the same language placeholders as the OpenAI profile. |

**Restore Default** restores the prompt for the current profile. [Prompt defaults](../livetranslate/config/defaults.py) · [PLaMo prompt builder](../livetranslate/translation/plamo/prompt.py) · [Hy-MT3 prompt builder](../livetranslate/translation/hymt/prompt.py)

## Subtitle and OBS

### Subtitle window

| Setting | Default | What it controls |
| --- | --- | --- |
| **Enabled** | Off | Shows the standalone desktop subtitle window. OBS has its own enable switch. |
| **Click-through** | Off | Passes mouse clicks to the window behind the desktop subtitle. Turn it off before dragging with the middle mouse button. |
| **Window Width** | 1200 px | Sets the desktop subtitle window width. Set the Browser Source width separately in OBS. |
| **Sentences** | 1 | Most recent caption rows to render in each visible layer. Periodic ASR fixes the rendered count to one. |
| **Line Spacing / Border Radius** | 8 px / 8 px | Sets the space between subtitle layers and the caption container’s corner rounding. |
| **Color / Opacity / Background Image** | Black at 76/255, no image | Controls the caption backdrop. Choosing an image disables the container color and opacity controls. Clear the image to edit those controls again. |
| **Reset** | — | Restores subtitle layout and timings. Window position, desktop enable state, OBS enable state and OBS port are preserved. |

### OBS Browser Source

**Enable OBS subtitles** starts a loopback-only browser overlay. **Local port** defaults to `8765` and accepts `1024–65535`. Copy the URL after confirming your settings, then add it as a **Browser Source** in OBS on the same PC. If binding fails after a port change, the panel shows the still-active address when one exists. Free the requested port and select **Retry**, or choose another one. The configured subtitle design applies to the Browser Source. [OBS server](../livetranslate/desktop/obs.py)

### Text lines

The default stack shows the original (21 pt, light text) and primary translation (25 pt, yellow). Add, select, reorder, disable, or remove layers in **Text Lines**.

| Setting | What it controls |
| --- | --- |
| **Enabled** | Shows the layer and lets an extra translation layer request its language. |
| **Type / Language** | **Original** shows the recognized text. **Translation (Target Language)** follows the main target. **Extra Translation** gets a separately selected language. Each distinct enabled extra target can add its own translation request while desktop or OBS subtitles are enabled. |
| **Font / Font Size / Color / Opacity** | Sets per-layer typeface, size in points, text color and transparency. |
| **Align** | Places the text at the left, center or right of its layer. |
| **Outline / Outline Color / Outline Width** | Controls the stroke around characters for readability over video. |
| **Background Image** | Sets a background image for the selected layer. |
| **Entry / Exit Animation / Duration** | Selects none, fade or a directional slide and sets the transition time in milliseconds. |

### Subtitle timing

| Setting | Default | What it controls |
| --- | --- | --- |
| **Auto Hide** | 5 s | Hides stale captions after the configured delay. `0` leaves the captions visible. |
| **Hide Animation / Duration** | Fade / 300 ms | Sets the subtitle container’s hide/show transition. |
| **Translation Length Threshold 1 / 2** | 5 / 35 characters | Uses the longest enabled translated layer to choose a hold time. Lengths below the first are short, lengths from the first up to the second are medium, and lengths at or above the second are long. |
| **Minimum Display Time** | 500 / 2000 / 4000 ms | Sets the time a short, medium or long row is held before a replacement may take over. Periodic mode sets all three hold times to zero so subsequent hypotheses can refresh immediately. |

[Subtitle mode defaults](../livetranslate/subtitles/defaults.py) · [Desktop display timing](../desktop/src/display.js) · [Browser display timing](../livetranslate/resources/obs/overlay.js)

## Overlay Style

The desktop history overlay has its own style and window controls. This tab also shows a preview of the current appearance.

| Setting | What it controls |
| --- | --- |
| **Preset / Reset to Default** | Applies a saved palette and font sizing or returns to the default high-contrast preset. Editing a style field marks the preset as Custom. |
| **Original / Translation Font, Size and Color** | Sets typography for the two kinds of text in the desktop history overlay. |
| **Timestamp Color** | Colors the timing and status metadata. |
| **Container / Header Color and Opacity** | Controls the two background fills independently. |
| **Border Radius** | Rounds the overlay container’s corners. |
| **Window Opacity** | Sets opacity for the entire overlay, including its text. |
| **Reset Window Positions** | Resets saved overlay and subtitle positions when confirmed. |

The overlay header and its `⋯` menu also expose always-on-top, Mini/Full view, auto-scroll, taskbar visibility, click-through, logs, subtitle toggles and clearing the caption list. [Overlay settings UI](../desktop/src/settings/StylePanel.vue) · [Overlay controls](../desktop/src/Overlay.vue)

## Benchmark and Changelog

**Benchmark** lists the project’s model comparison and context studies in your UI language, with a link to the published reports. **Changelog** shows the release notes included with this installation.

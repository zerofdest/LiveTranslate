# LiveTranslate architecture

LiveTranslate runs the audio pipeline and translation orchestration in Python. A Tauri 2 desktop process provides the windows and tray, and Vue 3 renders the settings, overlay and captions. The same caption pipeline can publish a browser source for OBS. The local translation gateway, the desktop command connection and the OBS listener each have their own transport. [Python desktop host](../livetranslate/desktop/host.py) · [Tauri entry point](../desktop/src-tauri/src/main.rs) · [Vue entry point](../desktop/src/main.js)

```mermaid
flowchart TD
    Audio["WASAPI loopback and microphone"] --> VAD["Paired VAD"]
    VAD --> ASR["CrispASR inference"]
    ASR --> Overlay["Desktop overlay"]
    ASR --> Translation["Translation queue"]
    Translation --> Overlay
    Translation --> Captions["Complete caption row"]
    Captions --> Window["Desktop subtitle window"]
    Captions --> OBS["OBS Browser Source"]
```

## Startup and settings

The launcher reads `data/user_settings.json` and opens the first-run wizard if the file is absent. Setup runs separately before the desktop starts loading models. Quick Setup selects pinned assets for supported hardware. Custom Setup validates the chosen paths and settings before saving. Relative paths resolve from the application root, which is the source directory or, in a portable build, the directory containing `LiveTranslate.exe`. [Launcher](../livetranslate/launcher.py) · [First-run plan](../livetranslate/config/first_run.py) · [Path resolution](../livetranslate/paths.py)

For managed local translation, the launcher owns the gateway and starts `llama-server` in its helper process. The helper probes the raw server's `/health` endpoint and reports readiness to the launcher. In parallel, the Python desktop process preloads the native ASR and VAD before starting the Tauri frontend. Native ASR registers the inference backends before the VAD worker opens its CPU context. The GUI adopts the preloaded engine. Its translation worker waits for the local backend, while calls to the translation gateway receive HTTP 503 during startup. Startup timing is recorded across processes from a shared clock origin. [Desktop bootstrap](../livetranslate/app.py) · [Server helper](../livetranslate/terminal_tabs.py) · [Startup trace](../livetranslate/startup.py)

Settings opens an editable copy. Confirm merges changed fields against the original snapshot, validates the result, prepares a replacement translator where required and persists the settings atomically. The desktop and launcher exchange committed revisions over authenticated loopback IPC. The launcher updates gateway settings after a commit, so a request can use one snapshot for its language pair, prompt, timeout, glossary and history count. Changes to the effective server command, the ASR model or runtime paths, or the UI language can trigger a managed restart. VAD thresholds and timing are applied on the VAD worker at a frame boundary. A recognition-mode change takes effect at an available speech boundary. [Settings transaction](../livetranslate/config/service.py) · [Launcher coordination](../livetranslate/launcher.py) · [Settings IPC](../livetranslate/config/ipc.py)

## Audio capture and model ownership

Audio capture can use Windows playback loopback, a microphone or both. Capture converts the selected sources to mono float PCM at 16 kHz and uses independent resampling state for each input. If an idle WASAPI loopback stops delivering data packets, capture fills missing audio on its real-time clock so that the VAD can still confirm silence. Microphone-only mode consumes full chunks as they arrive. If a selected endpoint fails, the combined capture pauses and reports the device error. [Audio capture](../livetranslate/audio/capture.py) · [Resampler](../livetranslate/audio/resample.py)

A VAD worker reblocks PCM into 320-sample (20 ms) frames. It calls the paired Silero + Euphon detector through `crispasr.dll` using both model paths joined by `+`. The pair runs on the CPU with a continuous native stream state across ASR cuts. A separate ASR worker owns the recognizer and tries GPU acceleration. Both Cohere variants use the `cohere_v2` backend, and Haas-ja v1.5 uses `haas`. Haas-ja forces Japanese. Cohere Auto leaves language selection to native inference by omitting the explicit language argument. [Native bindings](../livetranslate/asr/native.py) · [Worker and model selection](../livetranslate/asr/crispasr.py) · [Language options](../livetranslate/config/languages.py)

On an audio source switch, the workers reuse their loaded models when model identity is unchanged. A new capture-session generation gets new audio and segment queues and resets the VAD on its first frame. The pipeline drops recognition results from superseded generations as they return. Native ASR calls finish on their owning thread, and the ASR model lifetime lock prevents old and new recognizers from loading simultaneously. On normal stop, the workers drain already emitted segments. A speech round still awaiting a VAD endpoint receives no synthetic silence flush. [Capture sessions](../livetranslate/asr/crispasr.py) · [Pipeline controller](../livetranslate/pipeline/controller.py)

## Speech boundaries and Periodic ASR

The detector starts a speech round when probability reaches the positive threshold, with up to one frame of pre-roll. Below the negative threshold, it records a tentative endpoint at the end of the first low-probability frame. A later low frame can confirm that endpoint once the configured silence duration has elapsed. The positive threshold cancels the candidate. Probabilities between the two thresholds preserve it. Minimum speech is measured to the tentative endpoint for silence-triggered segments. The time spent waiting for silence confirmation adds no duration to that measurement. [Endpoint detector](../livetranslate/asr/crispasr.py)

| Trigger | Endpoint mode | Periodic ASR |
| --- | --- | --- |
| Speech continues | Buffers the current segment. | Runs complete-window recognition after 2 s of buffered audio, then at the configured interval while the round is active. The first deadline is fixed and the recurring schedule stays on the sample clock. |
| Silence confirmed | Recognizes audio through the first low frame. | Recognizes audio from the previous ASR window start, or the round start for its first request, through the frame that confirmed silence. |
| Max speech reached | Emits the current PCM and continues in speech state. | Runs a final recognition on the remaining window and ends that speech round. The duration is measured from the latest accepted punctuation cut or from the round start. |

Periodic requests enable native word timestamps. They count sentence-ending marks in the transcript, treating a run of ASCII periods as one mark and recognizing `。 ! ！ ? ？` in addition to periods. When the transcript contains at least two marks, the code searches backward through punctuation-bearing words and matches them against the transcript. A valid end timestamp for the earlier of the final two punctuation-bearing words becomes the next starting sample. If the word punctuation does not agree with the transcript or the timestamp falls outside the window, the window keeps its current start. [Sentence-cut implementation](../livetranslate/asr/native.py)

A cut resets only the Max speech clock, at the audio boundary implied by that timestamp. The original periodic deadlines and pending silence candidate stay in place. The worker retains the frame containing the next window start and any frames needed for a silence replay. Final requests run the normal recognizer without word-timestamp cuts. [Periodic window handling](../livetranslate/asr/crispasr.py)

The current window's entire transcript goes to the overlay and translation pipeline, so successive Periodic results can revise or overlap earlier text. The accepted punctuation prefix goes to context separately. It is held until the next trigger in the same generation. A silence trigger discards the pending prefix before replaying the previous window, while another periodic or Max speech trigger commits it before processing its own result. This decision still runs if the next recognition returns empty text or rejected filler. Endpoint results can commit their full recognized text. [ASR and translation queue ordering](../livetranslate/pipeline/controller.py)

Periodic ASR lets the recognizer make progress across sustained speech and fast speaker handoffs by reusing its complete-window decoding path before a pause arrives. Both modes ingest a single PCM stream. Simultaneous voices are decoded together. Actual caption latency also includes the inference queue, model runtime and translations, so more frequent requests or extra target languages can build up a backlog. [Session queues](../livetranslate/asr/crispasr.py) · [Translation scheduling](../livetranslate/pipeline/controller.py)

## Translation routing

The controller filters empty and punctuation-only text, selected filler, isolated characters and single-character repetitions. It assigns an ID to accepted text and sends the transcript to the overlay immediately. A single FIFO worker processes the primary target and any distinct extra targets for the desktop subtitle window or OBS. Matching source and target languages reuse the source text. The same shortcut applies to a `zh` source with `zh-hans` or `zh-hant` as the target. [Pipeline controller](../livetranslate/pipeline/controller.py) · [Language matching](../livetranslate/config/languages.py)

| Backend | Request construction |
| --- | --- |
| OpenAI-compatible API | A reusable HTTPX client sends one complete Chat Completions request per translated target. Prior source segments are separate user messages. The final user message carries the translation instruction and current source in a text part. Per-model options govern thinking controls, optional JSON-schema output, proxy and token pricing. |
| PLaMo 3 | The gateway builds the model's PFML3 prompt from the current text, configured languages and applicable context or glossary terms. It calls raw `/v1/completions` on a private llama-server port. It retries an empty result once. If both attempts are empty, the backend returns the source and a warning. LiveTranslate shows the warning on the corresponding caption line. |
| Hy-MT3 | The gateway builds a raw completion prompt containing the translation instruction, prior sources where applicable and glossary matches. It passes this prompt to llama-server's `/v1/completions` endpoint once. |

[API translation client](../livetranslate/translation/translator.py) · [PLaMo gateway](../livetranslate/translation/plamo/gateway.py) · [Hy-MT3 gateway](../livetranslate/translation/hymt/gateway.py)

Both local model families use one process-scoped source history in the launcher. The store keeps the latest 21 records and exposes up to 20 prior sources to a marked desktop request. A context count of zero omits history from the prompt while collection continues. The desktop sends committed sources over settings IPC using monotonically increasing segment IDs so retrying an acknowledged write cannot duplicate a record. API models keep their own in-memory source context. Normal shutdown drains translation and clears shared history. [Source history store](../livetranslate/translation/history.py) · [Launcher dispatcher](../livetranslate/launcher.py)

For local models, saving an enabled glossary compiles a shared index and backend-specific artifacts under `data/`. The settings transaction can roll back those files if preparation or persistence fails. Each gateway request looks up matching terms in its current source and formats them for its backend. [Glossary compiler and index](../livetranslate/translation/glossary.py) · [Settings transaction](../livetranslate/config/service.py)

## Local gateway contract

The gateway listens on `127.0.0.1`. For PLaMo, the configured port belongs to the gateway and the raw llama-server receives a separate port. For Hy-MT3, the configured port belongs to llama-server and the launcher allocates a gateway port each time. The URL in Settings or the model terminal identifies the running gateway. [Gateway setup](../livetranslate/launcher.py) · [Local server configuration](../livetranslate/translation/local/config.py)

| Request | Behavior |
| --- | --- |
| `GET /v1/models` | Lists the selected managed model. |
| `POST /v1/chat/completions` | Translates the last user message. Its content can be a plain string or a text part. The committed language pair, prompt and glossary apply. The translation appears as a string in `choices[0].message.content`. |
| `POST /v1/chat/completions` with `"stream": true` | Returns Chat Completions SSE events after the whole translation has finished, with an optional usage chunk. |
| Chat Completions with `Authorization: Bearer flusher` | Returns a JSON-encoded string in `choices[0].message.content` with `sentence` for the translated text and `src` for the configured source code or `und` in Auto. This gives YoutubeLiveChatFlusher a direct path for chat and subtitle text. |

External Chat Completions requests are independent and omit desktop source history. The managed desktop request identifies itself with `X-LiveTranslate-Client: LiveTranslate` and can specify `X-LiveTranslate-Target-Slot` for a stable configured extra language. The managed PLaMo client also negotiates an internal two-record response for an actual empty-result retry, so it can restart its socket read timeout and retain the first attempt's reported usage. [Gateway handler](../livetranslate/translation/plamo/gateway.py) · [Managed request client](../livetranslate/translation/plamo/client.py) · [Protocol fields](../livetranslate/translation/protocol.py)

## Caption delivery and OBS

The desktop overlay receives the transcript and primary translation independently. After the FIFO has resolved all enabled caption languages, the Python host emits one row containing the original and translated lines, including per-line diagnostics where applicable. The standalone subtitle window and OBS start displaying the same completed row. Clearing the display records the highest seen message ID, so a still-running translation cannot republish a cleared row. The effective Periodic subtitle settings show one row with zero minimum display hold. The endpoint-mode preferences stay in the saved profile for later use. [Pipeline publication](../livetranslate/pipeline/controller.py) · [Desktop event ordering](../livetranslate/desktop/host.py) · [Effective subtitle settings](../livetranslate/subtitles/defaults.py)

The OBS listener serves a transparent overlay at its loopback root URL and publishes caption and style snapshots over `/events` using server-sent events. A reconnecting browser source gets the latest retained rows and their age, allowing auto-hide to respect when the caption originally arrived. It can read the overlay assets and configured background images. The listener matches requests to its local address and keeps desktop commands and translation settings on their own connections. When the port changes, the existing listener stays active until the replacement starts successfully. OBS uses the overlay as a scene source and handles compositing, recording and broadcast. [OBS listener](../livetranslate/desktop/obs.py) · [Browser renderer](../livetranslate/resources/obs/overlay.js)

## Source and tests

| Area | Entry points |
| --- | --- |
| Startup, settings migration and transactions | [Startup tests](../tests/test_startup_critical_path.py), [settings tests](../tests/test_settings_transactions.py), [launcher tests](../tests/test_runtime.py) |
| Audio, VAD, recognition and session lifetime | [Audio and ASR tests](../tests/test_audio_asr.py), [capture tests](../tests/test_capture_streaming.py), [engine lifetime tests](../tests/test_engine_lifetime.py) |
| Translation protocols, caption ordering and OBS | [Translation tests](../tests/test_translation.py), [pipeline tests](../tests/test_pipeline.py), [OBS tests](../tests/test_obs.py) |
| Native Windows smoke tests and test commands | [Test guide](../tests/README.md) |
| Feature-to-file navigation | [Codebase map](../CODEBASE_MAP.md) |

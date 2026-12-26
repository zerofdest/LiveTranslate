# Changelog

## 2026-12-26
- **Desktop.** The Windows interface now uses Tauri 2 and Vue 3 for setup, settings, the transcript overlay, subtitles, logs, and tray actions. UI, recognition, and translation languages can be selected separately.
- **Quick Setup.** The first-run wizard selects CrispASR and llama.cpp b13141 packages and downloads both VAD models. Eligible non-NVIDIA discrete GPUs with more than 2 GiB of dedicated VRAM use Vulkan. Quick Setup selects Cohere Transcribe 2 from 8 GiB and PLaMo 3 Translate 2B from 4 GiB, with smaller models below those thresholds. Custom Setup accepts existing runtimes and external translation APIs.
- **Startup and settings.** Native ASR and VAD preload while the local translation server starts. Startup timing spans the processes. Settings changes are validated before an atomic save, and recovery backs up unreadable settings before a confirmed reset.
- **Native ASR and VAD.** CrispASR runs Cohere Transcribe 2 or 2 Nano for multilingual recognition and Haas-ja v1.5 for Japanese. Source-language changes select the corresponding configured model and can prompt for a Haas-ja download. Silero VAD 6.3 and Euphon VAD-R run together on 20 ms frames.
- **Audio capture.** Capture Windows playback, microphone audio, or both. Idle WASAPI loopback fills in silence so VAD can confirm endpoints. Microphone-only capture advances by sample count, and each source is resampled with a SpeexDSP Q5–based filter. Switching inputs reuses unchanged ASR and VAD models and ignores stale recognition results. If a selected device disappears, capture pauses and Audio settings open.
- **Periodic ASR.** The first check runs after 2 seconds of speech, followed by the configured interval. With at least two sentence-ending marks and a valid cut timestamp, the earlier of the final two marks starts the next window and resets Max speech while keeping the recognition schedule. ASR segments now use an unbounded queue. The cut prefix waits for the next trigger before entering translation history and is discarded if silence triggers a replay. Endpoint mode is still available.
- **Translation backends.** Setup defaults to llama.cpp Local and supports PLaMo 3 Translate 0.8B and 2B, Hy-MT3 1.8B, and OpenAI-compatible API profiles. Local settings expose model selection, context size, generation limit, parallel slots, timeout, and supported sampling parameters.
- **OpenAI-compatible gateway and Flusher.** Managed models expose GET /v1/models and POST /v1/chat/completions. The Flusher API key selects the response format used for YouTube live chat translation. SSE is sent after translation completes. External calls are independent of the desktop session's source history.
- **Translation history and glossary.** Local translation keeps source history in memory and uses the previous three source segments by default. A context count of zero omits history from the prompt. PLaMo and Hy-MT3 share a glossary index and format matching terms for each model.
- **Translation results.** PLaMo retries an empty response once and reports a line-level diagnostic if the retry is also empty. Matching source and target languages skip inference, including zh to zh-hans or zh-hant. Distinct additional caption targets are processed in order.
- **Synchronized captions.** The transcript overlay shows recognized text immediately. The desktop subtitle window and OBS receive the same complete row once all enabled caption languages have returned a translation or an error. Clearing the display also discards pending older rows. Periodic mode shows one row with a minimum hold of zero and preserves the saved Endpoint display settings. Translation length thresholds and minimum display time controls are shown when Periodic is off.
- **OBS Browser Source.** OBS captions run independently of the desktop subtitle window. A reconnecting browser source receives the current captions and styles. If a port change fails, the active URL stays available, and the requested port can be retried in Subtitle settings.
- **Display controls.** The searchable font picker loads installed Windows fonts on demand for the interface, transcript overlay, and subtitle layers. The manual file export menu has been removed. Right-click still copies text.
- **Windows packaging.** The PyInstaller onedir build bundles Python, client dependencies, the Tauri frontend, and third-party notices. Keep _internal and tools next to LiveTranslate.exe. Models and inference engines are configured separately. The build runs an offline bundle check before creating Livetranslate-Windows-x64.zip.
- **Documentation.** Updated the four README languages and the installation, settings, architecture, and benchmark guides. Benchmarks cover PLaMo 3 versus Hy-MT3 and different source history formats and lengths. The complete changelog is now available in Japanese in the project docs and in Settings.

## 2026-12-23
- Removed automatic transcript persistence, ASR input WAV/log saving, and the Transcripts settings tab. Existing files and manual overlay export are unchanged.

## 2026-12-16
- ASR remains commit-only. Removed incremental translation, the per-model output toggle, and partial subtitle UI; benchmark now ranks complete-response latency.

## 2026-08-17
- Incremental ASR sentence segmentation switched from PySBD to yasbd-lib (#37): API-compatible with no behavior change, adds native rules for Korean and 16 more languages (Korean previously fell back to English rules), and is much faster on long text
- Fixed empty translations showing up as untranslated same-language text with DeepSeek (#38): DeepSeek defaults to thinking mode ON and only accepts thinking.type=disabled to turn it off, while the previously sent enable_thinking=false is a Qwen-style flag it ignores; the model edit dialog now has a "Disable thinking" style selector (auto-detect / DeepSeek·Volcano Ark·GLM / Qwen·DashScope·SiliconFlow / self-hosted vLLM·SGLang / OpenAI·Grok reasoning_effort / do not send), auto-detect no longer sends unknown parameters to official OpenAI-style endpoints that reject them, and a diagnostic warning is logged when reasoning burns the whole token budget and returns an empty completion
- Fixed settings windows overflowing the screen at 150%+ DPI scaling, which left the OK/Cancel buttons unreachable (#39): the model edit dialog and control panel tabs now scroll when needed, and window heights are clamped to the screen's usable area
- Install and update no longer write download caches to the system drive: the portable build keeps the uv cache and managed Python inside the app folder, and the install/update scripts keep pip's cache and temp files inside the project folder, cleaned up after a successful install

## 2026-07-11
- Fixed Fun-ASR-Nano first load: the Qwen3-0.6B weight download could be killed by the 180s worker startup timeout (#32); weights are now fetched up-front in the model download phase, so worker startup no longer waits on large downloads
- Fixed model detection misses caused by the ModelScope 1.38+ cache location change (#32, #33): all cache layouts across SDK versions are recognized, so upgrading the SDK no longer re-downloads existing models
- Qwen3-0.6B weights can now be downloaded from ModelScope; ModelScope-hub users are no longer forced through HuggingFace (#33)

## 2026-06-20
- New "Remote Whisper" ASR engine: offload speech recognition to a separate GPU machine (ships `asr_server.py` server), so a box without a GPU can still transcribe in real time
- New "WebID / ID Verify" translation prompt preset, tuned for video identity-verification calls
- ASR now runs in an isolated subprocess: the worker auto-restarts on crash/timeout and recycles when memory grows past a threshold, so a recognition failure no longer drags down the UI
- Subtitle window mouse click-through (#28): a toggle in the subtitle settings plus a "Subtitle Click-through" tray shortcut; when on, clicks pass to the window behind (middle-click drag is disabled while on — turn it off to reposition)

## 2026-05-10
- New "Export to file" menu: original / translation / combined formats, accessible from overlay right-click menu and tray menu
- New "Transcript persistence" (enabled by default): each session creates 3 files under `transcripts/` (original / translation / combined), appended in real time per segment — no longer bounded by the 50-message overlay cap
- Settings panel "Cache" tab: added "Transcript persistence" group with toggle and open-folder button
- Memory ceiling protection: tray notification shown once when RSS exceeds 4096MB, advising restart (ASR backends keep native-side workspaces/caches that Python GC and `torch.cuda.empty_cache` may not reclaim)
- New `MEM[asr#/tick]` log lines: per-ASR-call RSS / GPU (alloc/reserved) / audio duration / overlay message count / VAD buffer length for memory diagnostics

## 2026-04-20
- Removed Qwen3-ASR engine (ONNX + GGUF hybrid had compatibility issues; model files and llama.cpp runtime dependencies cleaned up)
- Model config: new "Advanced Parameters" group — `temperature`, `top_p`, `max_tokens`, `frequency_penalty`, `presence_penalty`, `seed`, each gated by an independent "Override" checkbox (unchecked = use server default)
- Model config: new `extra_body` (JSON) field for provider-specific parameters (e.g. `thinking_budget`, `reasoning_effort`), validated on save
- Fix: Anime-Whisper download dialog was a silent no-op when the model was not cached
- Fix: settings panel "Changelog" tab showed blank (regex expected H3 but files used H2 headings — broken since the tab was added in March)

## 2026-04-18
- New ASR engine: Anime-Whisper (litagin/anime-whisper), Japanese-only, specialized for anime / galgame speech (breaths, sighs, non-verbal sounds)
- Fix HF cache detection: aborted downloads leaving empty dirs no longer trigger false "cached" state

## 2026-03-31
- Pipeline thread split: capture+VAD+ASR was a single thread; now capture and ASR run on separate threads, so long-segment ASR no longer blocks live RMS/VAD bar updates
- ASR scheduling uses a bounded queue (16 segments); oldest interim segments are dropped when full to prevent backlog-induced latency

## 2026-03-26
- Default translation prompt improvements: added ASR error-correction rules (fix typos/homophones from context) and fluency rules (avoid word-for-word literal translation)

## 2026-03-25
- Style tab: new "Reset window positions" button — subtitle window returns to (100,100), overlay returns to bottom-right of screen
- Subtitle window default position changed from bottom-center to (100,100); minimum height adjusted to 200px
- Window position restore now validates against the visible screen area (`availableGeometry` excludes the taskbar); height changes clamp to screen bounds to prevent windows from being pushed off-screen

## 2026-03-24
- Subtitle window: auto word-wrap for long text (no more split segments), smooth height animation, pixmap render cache
- Overlay & subtitle window: position/size persistence across restarts
- Overlay: compact mode toggle animation
- Settings: removed valid-key whitelist restriction

## 2026-03-23
- Rebranded LiveTrans → LiveTranslate
- Model config: streaming toggle, structured output, context count, disable thinking (default on)
- Streaming translation display in overlay
- Prompt improvements: no alternatives, instant apply
- Repetition loop detection and user warning
- ASR engine labels: Accurate / Fast
- Changelog tab in settings panel

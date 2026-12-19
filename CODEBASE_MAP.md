# LiveTranslate Codebase Map

Snapshot: LiveTranslate with centralized SettingsService. Navigation hints, not a substitute for current source. Search this map for the requested feature rather than loading it wholesale. Verify symbols before editing; update only affected entries when behavior or locations change.

All source paths below are relative to `livetranslate/`; test and startup paths are relative to the repository root. `path::Class.method` denotes a symbol, not a line number.

## Feature-to-code index

| Feature / search anchors | Primary location | Related locations |
|---|---|---|
| Startup, process lifetime, managed restart | `launcher.py::main`, `launcher.py::_launch`, `launcher.py::restart_after_exit` | `_start.bat`, `__main__.py`, `app.py::main` |
| Canonical paths, portable install, user data | `paths.py` | `paths.py::resolve_user_path`, `config/settings.py`, `config/defaults.py` |
| Settings draft, Confirm, Cancel, commit, validation and notification | `config/service.py::SettingsService.commit_changes`, `config/service.py::SettingsService._publish` | `ui/settings/panel.py::ControlPanel._collect_draft_settings`, `ui/settings/panel.py::ControlPanel._commit_confirmed_settings`, `config/settings.py::_save_settings`, `config/settings.py::_merge_draft_changes` |
| ASR/VAD model selector, DLL path, version/download | `ui/settings/crispasr_local.py::CrispASRLocalSettings` | `asr/local_settings.py`, `asr/native.py::missing_runtime_files`, `ui/settings/runtime_validation.py` |
| VAD thresholds, minimum silence, minimum speech, Max speech | `asr/crispasr.py::VADEndpointDetector.process`, `asr/crispasr.py::VADEndpointDetector.update_parameters` | `asr/local_settings.py`, `asr/crispasr.py::ASRSettings.from_settings`, `ui/settings/crispasr_local.py::CrispASRLocalSettings.get_settings` |
| ASR hot update vs restart | `asr/local_settings.py::asr_restart_key`, `pipeline/controller.py::LiveTranslateApp._configure_crispasr` | `config/service.py::SettingsService._restart_key`, `asr/crispasr.py::ASRSettings.model_key`, `asr/crispasr.py::CrispASREngine.update_runtime_settings` |
| Native DLL, ctypes ABI, Silero inference, ASR inference | `asr/native.py::CrispASRLibrary`, `asr/native.py::SileroVAD.probability`, `asr/native.py::ASRModel.transcribe` | `asr/native.py::_bind`, `asr/native.py::get_library` |
| Audio capture, WASAPI loopback, microphone, resampling | `audio/capture.py::AudioCapture` | `pipeline/controller.py::LiveTranslateApp._capture_loop`, `config/defaults.py` |
| PCM buffering, VAD/ASR worker queues, segmentation | `asr/crispasr.py::_CaptureSession._run_vad`, `asr/crispasr.py::_CaptureSession._run_asr` | `asr/crispasr.py::_CaptureSession._put_segment`, `asr/crispasr.py::_CaptureSession.feed_audio`, `asr/crispasr.py::VADEndpointDetector` |
| Audio source changes, session invalidation | `pipeline/controller.py::LiveTranslateApp._start_crispasr_session`, `pipeline/controller.py::LiveTranslateApp._is_current_crispasr_session` | `asr/crispasr.py::CrispASREngine`, `app.py::main` |
| ASR result processing, translation ordering, extra subtitle languages | `pipeline/controller.py::LiveTranslateApp._process_segment_text`, `pipeline/controller.py::LiveTranslateApp._translation_loop` | `pipeline/controller.py::LiveTranslateApp._translate_segment`, `pipeline/controller.py::LiveTranslateApp._translate_extra_langs`, `subtitles/lines.py` |
| OpenAI-compatible request, API/proxy, timeout, reasoning, JSON, repetition detection | `translation/translator.py::Translator._build_request_kwargs`, `translation/translator.py::Translator._translate_sync` | `translation/translator.py::Translator.translate`, `translation/translator.py::make_openai_client`, `translation/translator.py::thinking_disable_body`, `ui/dialogs.py::ModelEditDialog` |
| Local translation models, llama-server arguments, port, host, sampling | `translation/local/config.py::server_command`, `translation/local/config.py::local_model_config` | `translation/local/catalog.py`, `ui/settings/translation_local.py::LocalTranslationSettings`, `launcher.py::_run_server_tab` |
| Runtime path checks, version probe, Confirm/download retry and cancel | `ui/settings/runtime_validation.py::RuntimeProbe`, `ui/settings/runtime_validation.py::RuntimeConfirmation` | `ui/settings/crispasr_local.py::CrispASRLocalSettings._interpret_version`, `ui/settings/translation_local.py::LocalTranslationSettings._interpret_build` |
| Runtime/model download and installation | `translation/local/downloads.py::download_asset`, `translation/local/downloads.py::_install_runtime` | `ui/settings/local_controls.py::_DownloadDialog`, `ui/settings/local_controls.py::LocalSettingsHelpers` |
| Local translation gateways, Google-compatible endpoint, PLaMo Flusher | `translation/plamo/gateway.py::PlamoService.translate`, `translation/hymt/gateway.py::HymtService.translate` | `translation/plamo/client.py::request_google`, `translation/plamo/client.py::flusher_url`, `launcher.py::_prepare_committed_local` |
| Shared local source-only history (latest 21 records), PLaMo and Hy-MT3 context | `translation/history.py` | `translation/plamo/gateway.py::PlamoService.translate`, `translation/hymt/gateway.py::HymtService.translate`, `translation/translator.py::Translator.record_source` |
| Hy-MT3 raw prompt, diagnostics, sampling | `translation/hymt/prompt.py::build_prompt`, `translation/hymt/diagnostics.py` | `translation/hymt/gateway.py::HymtService.translate`, `translation/local/config.py::sampling_options` |
| Shared glossary index, Unicode normalization, matching, compilation, rollback | `translation/glossary.py::GlossaryIndex.match`, `translation/glossary.py::prepare_glossary_settings`, `translation/glossary.py::get_glossary_index` | `data/glossary_index.json`, `config/service.py::SettingsService.commit_changes`, `launcher.py::_prepare_committed_local`, `translation/plamo/gateway.py::PlamoService._prepared_glossary`, `translation/hymt/prompt.py::build_prompt`, `ui/settings/translation_local.py::LocalTranslationSettings` |
| Prompt profiles and overrides | `translation/prompts.py`, `translation/translator.py::Translator._build_system_prompt` | `ui/settings/panel.py::ControlPanel._show_prompt_profile`, `ui/settings/panel.py::ControlPanel._collect_draft_settings` |
| Overlay, original and translated text, monitor, drag controls | `ui/overlay.py::SubtitleOverlay` | `ui/widgets/chat_message.py::ChatMessage`, `ui/widgets/monitor_bar.py::MonitorBar`, `ui/widgets/monitor_bar.py::VADProbabilityBar`, `ui/widgets/drag_handle.py::DragHandle`, `ui/style.py` |
| Standalone subtitle window, wrapping, animation, timing, auto-hide | `ui/subtitle_window.py::SubtitleWindow`, `ui/subtitle_window.py::_SubtitleTextWidget` | `ui/settings/subtitle.py::SubtitleSettingsWidget`, `subtitles/defaults.py`, `subtitles/lines.py` |
| Tray menus, model/language controls, notifications | `app.py::main`, `ui/tray.py::SilentTrayNotifications` | `ui/tray.py::WindowVisibilityAction`, `ui/message_box.py::SilentMessageBox`, `ui/widgets/drag_handle.py` |
| Language codes, locale strings, translated labels | `i18n.py`, `resources/locales/` | `translation/plamo/prompt.py::normalize_language_code`, `ui/settings/panel.py` |
| Transcripts, log files, export | `storage/transcripts.py::TranscriptWriter`, `ui/overlay.py::SubtitleOverlay.export_messages` | `storage/atomic.py::atomic_text`, `app.py::setup_logging`, `ui/log_window.py`, `paths.py` |
| Translation benchmark | `translation/benchmark.py::run_benchmark` | `ui/settings/panel.py::ControlPanel._run_benchmark`, `translation/translator.py` |

## Critical execution paths

- Startup: `_start.bat → __main__.py → launcher.main → app.main`. The launcher manages local translation server lifecycle; the GUI wires Qt signals and the pipeline.
- Settings: draft → `ControlPanel._confirm_settings` → runtime/download confirmation checks → `_commit_confirmed_settings` → `SettingsService.commit_changes`. Tray, Overlay, subtitle-window events, setup and launcher glossary recovery also use this service. The service merges patches/draft diffs, validates, normalizes model/target together, prepares/rolls back glossary, persists once, publishes a copied snapshot, then signals restart OR model/runtime changes. No direct settings writes outside the service. Startup resolves effective defaults via `initialize_effective`, then publishes once via `publish_initial`. Geometry-only commits do not notify ASR/Translator. Subtitle content-driven auto-resize is not a user position edit. Never confuse staged settings with committed settings.
- ASR configuration: `asr_restart_key` controls managed restart; `ASRSettings.model_key` identifies runtime/model/backend. VAD parameters and source language are runtime settings. Source-language capability is centralized in `i18n.py::source_languages_for_model`; Haas-ja-v1.0 forces `ja` at the settings transaction and ASR configuration boundaries. Settings drafts lock their selector immediately; overlay and tray follow the committed model. The controller preserves the engine for unchanged model identity; audio source revision can independently restart the session.
- Audio/ASR: `AudioCapture → LiveTranslateApp._capture_loop → CrispASREngine.feed_audio → _CaptureSession._run_vad → VADEndpointDetector.process → segment queue → _run_asr → controller ASR result queue → _process_segment_text`. Native Silero probability and ASR inference use ctypes bindings, not a WebSocket. VAD receives 512-sample frames at 16 kHz, and ASR inference runs separately. Each processed frame publishes an immutable `VADReading` (native probability, applied thresholds, detector state); the capture monitor forwards the latest reading to the overlay at its existing cadence, independent of ASR inference.
- VAD hot update: `CrispASREngine.update_runtime_settings → _CaptureSession.update_runtime_settings → _run_vad → VADEndpointDetector.update_parameters` on a frame boundary. Preserve active audio, timestamps, pending silence, and worker state. Max speech forces a segment boundary without resetting speech state. Minimum speech duration filters both confirmed and forced segments before ASR; the confirmed length excludes the silence confirmation wait.
- Glossary: Update + Confirm (or a confirmed source path change) → SettingsService → shared normalized trie compiled once to `data/glossary_index.json` (atomic write, revision validation and rollback). Model switches and unrelated settings reuse the same index. Both local gateways load the persisted revision into memory and match each request independently. Launcher migrates legacy committed artifacts or recovers a missing/invalid index. Only the current source is matched; the backend-specific prompt then formats matching terms.
- Translation: `_process_segment_text → translation queue → _translation_loop → _translate_segment → Translator.translate`. Filler-only, single-character and single-character repetition segments are dropped before queues, overlays and transcripts (ASR_IGNORED_TEXTS in defaults). Accepted original text is published without waiting for translation. One FIFO translation worker completes primary and additional subtitle translations in order. Every managed llama model records accepted sources once in data/source_history.txt before inference, including same-language and failed translations. Both gateways read that file independently on each request (including extra targets); GUI requests carry only the current text and languages. The Hy-MT3 launcher reserves a separate loopback gateway port for the GUI, preserving the configured raw llama-server port. Context count is shared in llama_cpp_local.context_turns; 0 still retains the latest 21 sources for re-enabling. History clears on shutdown/startup. API models retain their independent in-memory context.
- Local server restart: compare effective `server_command`, not every stored option. Local host is fixed to `127.0.0.1` in `translation/local/config.py`; the PLaMo launcher also enforces it.
- Paths: `paths.py` is the canonical location resolver. Persistent settings: `data/user_settings.json`; defaults: `config/defaults.py` (all application default settings; other modules import them). Direct audio capture shares the startup chunk duration. GUI, Translator and both local gateways share the translation API timeout; OpenAI-compatible clients preserve the separate connect timeout on hot update. Locale resources are under `resources/locales/`.

## Focused regression-test routing

Run `python -m pytest -q` from the repository root, or
`python -m pytest -q tests/test_<area>.py` during focused development.
The deliberately small suite is organized by core behavior, not one file per
helper or UI control. Test production code at the closest meaningful boundary;
see `tests/README.md` for coverage, maintenance criteria and Windows smoke checks.

| Area | Core tests |
|---|---|
| Audio capture, VAD segmentation, native ASR, live settings and session switching | `tests/test_audio_asr.py` |
| FIFO translation, shutdown drain, transcript storage and actual Qt subtitle/overlay output | `tests/test_pipeline.py` |
| Backend protocols (OpenAI, Hy-MT3, PLaMo/Flusher), context, error/usage handling | `tests/test_translation.py` |
| Shared persistent glossary matching, cache, revision and migration | `tests/test_glossary.py` |
| Settings validation, confirm/cancel, persistence, restart, GUI routing and glossary rollback | `tests/test_settings.py` |
| Launcher, local model routing/ports/paths, runtime assets and index recovery | `tests/test_runtime.py` |

Add a permanent regression only for a distinct critical behavior or demonstrated
high-impact failure. Extend the relevant scenario rather than adding a new
module for every small feature. Do not infer full coverage of removed fine-grained
checks; exercise affected minor features specifically when modifying them.

## Maintenance

Keep this as a small feature index, not a complete symbol dump. Use current source for details, update affected paths/symbols when files move or behavior changes, and avoid line-number references that become stale. Older `resources/CLAUDE.md` architecture descriptions of WebSocket/FireRed are not authoritative for this snapshot.

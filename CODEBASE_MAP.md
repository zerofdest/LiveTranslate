# LiveTranslate Codebase Map

Snapshot: LiveTranslate(20261218-105050).7z, rebuilt tests. Navigation hints, not a substitute for current source. Search this map for the requested feature rather than loading it wholesale. Verify symbols before editing; update only affected entries when behavior or locations change.

All source paths below are relative to `livetranslate/`; test and startup paths are relative to the repository root. `path::Class.method` denotes a symbol, not a line number.

## Feature-to-code index

| Feature / search anchors | Primary location | Related locations |
|---|---|---|
| Startup, process lifetime, managed restart | `launcher.py::main`, `launcher.py::_launch`, `launcher.py::restart_after_exit` | `_start.bat`, `__main__.py`, `app.py::main` |
| Canonical paths, portable install, user data | `paths.py` | `paths.py::resolve_user_path`, `config/settings.py`, `config/defaults.py` |
| Settings draft, Confirm, Cancel, apply | `ui/settings/panel.py::ControlPanel._collect_draft_settings`, `ui/settings/panel.py::ControlPanel._commit_confirmed_settings` | `config/settings.py::_save_settings`, `config/settings.py::_merge_draft_changes`, `ui/settings/panel.py::ControlPanel._apply_settings` |
| ASR/VAD model selector, DLL path, version/download | `ui/settings/crispasr_local.py::CrispASRLocalSettings` | `asr/local_settings.py`, `asr/native.py::missing_runtime_files`, `translation/local/downloads.py` |
| VAD thresholds, minimum silence, Max speech | `asr/crispasr.py::VADEndpointDetector.process`, `asr/crispasr.py::VADEndpointDetector.update_parameters` | `asr/local_settings.py`, `asr/crispasr.py::ASRSettings.from_settings`, `ui/settings/crispasr_local.py::CrispASRLocalSettings.get_settings` |
| ASR hot update vs restart | `asr/local_settings.py::asr_restart_key`, `pipeline/controller.py::LiveTranslateApp._configure_crispasr` | `ui/settings/panel.py::ControlPanel._commit_confirmed_settings`, `asr/crispasr.py::ASRSettings.model_key`, `asr/crispasr.py::CrispASREngine.update_runtime_settings` |
| Native DLL, ctypes ABI, Silero inference, ASR inference | `asr/native.py::CrispASRLibrary`, `asr/native.py::SileroVAD.probability`, `asr/native.py::ASRModel.transcribe` | `asr/native.py::_bind`, `asr/native.py::get_library` |
| Audio capture, WASAPI loopback, microphone, resampling | `audio/capture.py::AudioCapture` | `pipeline/controller.py::LiveTranslateApp._capture_loop`, `config/defaults.py` |
| PCM buffering, VAD/ASR worker queues, segmentation | `asr/crispasr.py::_CaptureSession._run_vad`, `asr/crispasr.py::_CaptureSession._run_asr` | `asr/crispasr.py::_CaptureSession._put_segment`, `asr/crispasr.py::_CaptureSession.feed_audio`, `asr/crispasr.py::VADEndpointDetector` |
| Pause/resume, source changes, session invalidation | `pipeline/controller.py::LiveTranslateApp._start_crispasr_session`, `pipeline/controller.py::LiveTranslateApp._is_current_crispasr_session` | `pipeline/controller.py::LiveTranslateApp.pause`, `pipeline/controller.py::LiveTranslateApp.resume`, `asr/crispasr.py::CrispASREngine`, `app.py::main` |
| ASR result processing, translation ordering, extra subtitle languages | `pipeline/controller.py::LiveTranslateApp._process_segment_text`, `pipeline/controller.py::LiveTranslateApp._translation_loop` | `pipeline/controller.py::LiveTranslateApp._translate_segment`, `pipeline/controller.py::LiveTranslateApp._translate_extra_langs`, `subtitles/lines.py` |
| OpenAI-compatible request, API/proxy, reasoning, JSON, repetition detection | `translation/translator.py::Translator._build_request_kwargs`, `translation/translator.py::Translator._translate_sync` | `translation/translator.py::Translator.translate`, `translation/translator.py::make_openai_client`, `translation/translator.py::thinking_disable_body`, `ui/dialogs.py::ModelEditDialog` |
| Local translation models, llama-server arguments, port, host, sampling | `translation/local/config.py::server_command`, `translation/local/config.py::local_model_config` | `translation/local/catalog.py`, `ui/settings/translation_local.py::LocalTranslationSettings`, `launcher.py::_run_server_tab` |
| Runtime/model download and installation | `translation/local/downloads.py::download_asset`, `translation/local/downloads.py::_install_runtime` | `ui/settings/translation_local.py::_DownloadDialog`, `ui/settings/crispasr_local.py::CrispASRLocalSettings` |
| PLaMo gateway, Google-compatible endpoint, Flusher | `translation/plamo/gateway.py::PlamoService.translate`, `translation/plamo/gateway.py::Handler` | `translation/plamo/client.py::request_google`, `translation/plamo/client.py::flusher_url`, `launcher.py::_prepare_plamo_gateway` |
| PLaMo prompt and source-only history | `translation/plamo/prompt.py::build_pfml3_prompt`, `translation/plamo/history.py` | `translation/plamo/gateway.py::PlamoService.translate`, `translation/translator.py::Translator.record_plamo_source` |
| Hy-MT3 raw prompt, diagnostics, sampling | `translation/hymt/prompt.py::build_prompt`, `translation/hymt/diagnostics.py` | `translation/translator.py::Translator._build_messages`, `translation/local/config.py::sampling_options` |
| Glossary parsing, matching, compilation, rollback | `translation/plamo/glossary.py::prepare_glossary_settings`, `translation/plamo/glossary.py::load_matching_glossary` | `translation/plamo/glossary.py::convert_glossary`, `translation/plamo/glossary.py::convert_hymt_glossary`, `ui/settings/panel.py::ControlPanel._commit_confirmed_settings`, `ui/settings/translation_local.py::LocalTranslationSettings` |
| Prompt profiles and overrides | `translation/prompts.py`, `translation/translator.py::Translator._build_system_prompt` | `ui/settings/panel.py::ControlPanel._show_prompt_profile`, `ui/settings/panel.py::ControlPanel._collect_draft_settings` |
| Overlay, original and translated text, monitor, drag controls | `ui/overlay.py::SubtitleOverlay` | `ui/widgets/chat_message.py::ChatMessage`, `ui/widgets/monitor_bar.py::MonitorBar`, `ui/widgets/drag_handle.py::DragHandle`, `ui/style.py` |
| Standalone subtitle window, wrapping, animation, timing, auto-hide | `ui/subtitle_window.py::SubtitleWindow`, `ui/subtitle_window.py::_SubtitleTextWidget` | `ui/settings/subtitle.py::SubtitleSettingsWidget`, `subtitles/defaults.py`, `subtitles/lines.py` |
| Tray menus, model/language controls, notifications | `app.py::main`, `ui/tray.py::SilentTrayNotifications` | `ui/tray.py::WindowVisibilityAction`, `ui/message_box.py::SilentMessageBox`, `ui/widgets/drag_handle.py` |
| Language codes, locale strings, translated labels | `i18n.py`, `resources/locales/` | `translation/plamo/prompt.py::normalize_language_code`, `ui/settings/panel.py` |
| Transcripts, log files, export | `storage/transcripts.py::TranscriptWriter`, `ui/overlay.py::SubtitleOverlay.export_messages` | `storage/atomic.py::atomic_text`, `app.py::setup_logging`, `ui/log_window.py`, `paths.py` |
| Translation benchmark | `translation/benchmark.py::run_benchmark` | `ui/settings/panel.py::ControlPanel._run_benchmark`, `translation/translator.py` |

## Critical execution paths

- Startup: `_start.bat → __main__.py → launcher.main → app.main`. The launcher manages local translation server lifecycle; the GUI wires Qt signals and the pipeline.
- Settings: draft → `ControlPanel._confirm_settings` → confirmation checks → `_commit_confirmed_settings` → persist → compare effective restart keys/command/UI language → restart OR `_apply_settings` → `settings_changed` → `LiveTranslateApp._on_settings_changed`. Never confuse staged settings with committed settings.
- ASR configuration: `asr_restart_key` controls managed restart; `ASRSettings.model_key` identifies runtime/model/backend. VAD parameters and source language are runtime settings. The controller preserves the engine for unchanged model identity; audio source revision can independently restart the session.
- Audio/ASR: `AudioCapture → LiveTranslateApp._capture_loop → CrispASREngine.feed_audio → _CaptureSession._run_vad → VADEndpointDetector.process → segment queue → _run_asr → controller ASR result queue → _process_segment_text`. Native Silero probability and ASR inference use ctypes bindings, not a WebSocket. VAD receives 512-sample frames at 16 kHz, and ASR inference runs separately.
- VAD hot update: `CrispASREngine.update_runtime_settings → _CaptureSession.update_runtime_settings → _run_vad → VADEndpointDetector.update_parameters` on a frame boundary. Preserve active audio, timestamps, pending silence, and worker state. Max speech forces a segment boundary without resetting speech state.
- Translation: `_process_segment_text → translation queue → _translation_loop → _translate_segment → Translator.translate`. Original text is published without waiting for translation. One FIFO translation worker completes primary and additional subtitle translations in order. PLaMo uses its gateway; other paths use the translator's request assembly and backend-specific prompts.
- Local server restart: compare effective `server_command`, not every stored option. Local host is fixed to `127.0.0.1` in `translation/local/config.py`; the PLaMo launcher also enforces it.
- Paths: `paths.py` is the canonical location resolver. Persistent settings: `data/user_settings.json`; defaults: `config/defaults.py` (all application default settings; other modules import them). Locale resources are under `resources/locales/`.

## Focused regression-test routing

Run from the repository root with `python -m pytest`. Tests import production modules directly and mock hardware, process or network boundaries; see `tests/README.md`. No test executes extracted source code.

Paths below are repository-root relative. Inspect existing tests for the touched behavior first.

| Area | Existing tests |
|---|---|
| VAD segments, silence, Max speech, concurrent workers | `tests/unit/test_vad_endpoint.py`, `tests/integration/test_crispasr.py` |
| Native DLL bindings and ASR validation | `tests/unit/test_crispasr_native.py`, `tests/unit/test_asr_shared_parameters.py` |
| Hot settings, engine lifecycle, restart policy | `tests/unit/test_asr_live_settings.py`, `tests/unit/test_asr_lifecycle.py`, `tests/ui/test_settings_transaction_qt.py`, `tests/ui/test_crispasr_local_settings.py` |
| Audio capture and startup | `tests/unit/test_audio_capture.py`, `tests/unit/test_asr_lifecycle.py` |
| Settings transactions and language binding | `tests/ui/test_settings_transaction_qt.py`, `tests/ui/test_language_selectors.py` |
| Local server, sampling, downloads | `tests/ui/test_translation_local_settings.py`, `tests/unit/test_local_models.py`, `tests/unit/test_local_download_assets.py`, `tests/unit/test_paths.py` |
| PLaMo gateway, glossary, history | `tests/integration/test_plamo_google_gateway.py`, `tests/unit/test_plamo_history_lifecycle.py`, `tests/ui/test_glossary_buttons.py` |
| Translation ordering, non-streaming, prompts, reasoning | `tests/integration/test_serial_translation.py`, `tests/unit/test_nonstream_translation.py`, `tests/unit/test_prompt_profiles.py`, `tests/unit/test_prompt_placeholder_removal.py`, `tests/unit/test_source_context_config.py`, `tests/unit/test_translator_thinking.py` |
| Hy-MT3 raw prompts and diagnostics | `tests/unit/test_hymt_raw.py`, `tests/unit/test_hymt_diagnostics.py` |
| Subtitle display and language binding | `tests/ui/test_subtitle_widgets.py`, `tests/unit/test_subtitle_target_binding.py` |
| Tray, silent dialogs | `tests/ui/test_tray.py`, `tests/ui/test_silent_dialogs.py` |

## Maintenance

Keep this as a small feature index, not a complete symbol dump. Use current source for details, update affected paths/symbols when files move or behavior changes, and avoid line-number references that become stale. Older `resources/CLAUDE.md` architecture descriptions of WebSocket/FireRed are not authoritative for this snapshot.

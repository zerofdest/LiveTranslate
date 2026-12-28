# LiveTranslate codebase map

Use the symptom to pick a starting point. Python paths below are relative to
[livetranslate/](livetranslate/). Desktop UI, build and test paths start at the repository root.

## Follow one utterance

1. **Capture.** `audio/capture.py` mixes WASAPI loopback and microphone input.
   Check `audio/endpoints.py` for device selection and `audio/resample.py` for rate conversion.
   Silence during idle loopback comes from capture. The controller feeds PCM to the engine.
2. **Segment.** In [asr/crispasr.py](livetranslate/asr/crispasr.py), follow
   `_CaptureSession._run_vad` → `VADEndpointDetector.process` → `_CaptureSession._run_asr`.
   [asr/native.py](livetranslate/asr/native.py) binds the CrispASR DLL and runs paired Silero/Euphon VAD and ASR.
3. **Accept text.** In [pipeline/controller.py](livetranslate/pipeline/controller.py),
   `_process_segment_text` filters noise, applies a unique language match from
   `asr/language_detection.py`, posts the original to the overlay and queues translation.
   The detected language applies to this result only.
4. **Translate.** In the same controller, follow `_translation_loop` → `_translate_segment`
   → `_publish_translation`. One FIFO worker handles the primary and extra targets.
   If the effective source matches the primary target, all translation requests are skipped.
   Check `config/languages.py` for `same_translation_language` (including zh → zh-hans/zh-hant).
5. **Publish captions.** `desktop/runtime.py` builds the subtitle event. In `desktop/host.py`,
   `Desktop.emit` suppresses late results after Clear and routes captions to the window and OBS.
   For same-language audio, `hide_same_language_subtitles` selects hidden or original-only captions.

## Diagnose ASR and history

| Symptom | Inspect first | Regression tests under `tests/` |
| --- | --- | --- |
| Missing CUDA DLLs | `CrispASRLibrary` and `_external_cuda_dirs` in `asr/native.py`; local directory first, then CUDA_PATH and PATH | `test_native_dll_loading.py` |
| Gaps or drift | `audio/capture.py` and the frame constants in `config/defaults.py` | `test_capture_streaming.py` |
| Early endpoint or missed periodic trigger | `VADEndpointDetector.process` and `update_parameters` in `asr/crispasr.py` | `test_audio_asr.py` |
| Wrong punctuation cut | `sentence_end_count`, `_japanese_comma_skip` and `ASRModel._punctuation_cut` in `asr/native.py` | `test_audio_asr.py`, `test_japanese_comma_split.py` |
| Old audio after switching devices | `_ModelWorkers.switch_source` in `asr/crispasr.py` and generation checks in `pipeline/controller.py` | `test_engine_lifetime.py` |
| Missing or repeated context | `_CaptureSession._run_periodic_asr` in `asr/crispasr.py`, then `_translation_loop` in `pipeline/controller.py` | `test_pipeline.py` |

A periodic hypothesis has a virtual end. The latest internal sentence mark needs a matching
word timestamp before the audio window can advance. If no sentence cut succeeds and the
effective source language (after the Unicode override) is Japanese, the latest Japanese comma
(`、`) qualifies when the prefix has at least 18 and the suffix at least 5 non-whitespace,
non-punctuation characters. This fallback uses the same word timestamp validation.
The worker translates the full hypothesis
and defers its accepted prefix for history. The next trigger commits that prefix only for the
same generation and translator. A silence trigger discards it before replay.

## Startup and settings

| Task | Python entry points |
| --- | --- |
| Trace process roles | `__main__.py` → `launch_entry.py`. The supervisor in `launcher.py` starts the GUI in `app.py` and helpers in `terminal_tabs.py`. |
| Change Quick Setup | `first_run.py` and `desktop/setup.py` handle setup. `config/gpu_probe.py` probes adapters. `config/first_run.py` selects runtimes and models in `build_plan`. |
| Debug preload or logs | `app.py` starts preload. See `startup.py` for timing and `asr/diagnostics.py` for native logs. |
| Locate settings or repair a failed load | `paths.py`, `launcher.py` (`_load_bootstrap`), `config/settings.py`, `storage/atomic.py` |
| Change a setting | See `config/defaults.py` for defaults, `config/normalize.py` for startup, `desktop/editor.py` for validation and `config/service.py` for `SettingsService.commit_changes`. |
| Debug restart or stale settings | `desktop/runtime.py` tracks saved, acknowledged and running revisions. Manual restart uses `restart_app` / `request_restart` in the Tauri bridge, waits for pending settings acknowledgement, and closes the native shell on the backend restart event. Follow `config/ipc.py` to `SettingsCoordinator` in `launcher.py`. |
| Change the shared ASR/VAD model folder | `crispasr_local.model_path` is used for both model types: `asr/crispasr.py` loads them, `desktop/editor.py` validates them, and `desktop/src/settings/AudioPanel.vue` provides separate ASR/VAD download buttons. `config/settings.py` removes the legacy VAD path without moving files. |
| Change ASR model or language | `desktop/runtime.py` (`Runtime._source`) handles model selection and the Haas download prompt. Check `config/languages.py` for constraints and `asr/local_settings.py` for `asr_restart_key`. |

## Translation backends

Paths in this section start at [livetranslate/translation/](livetranslate/translation/).

- **API requests and billing.** Start with `configuration.py` for validation and client setup,
  `translator.py` for requests, responses and cost, and `prompts.py` for prompt profiles.
- **Local installation.** `livetranslate/assets.py` lists all runtime versions, release URLs, package variants, model revisions, sizes and hashes. Update each pin together with its SHA-256. `local/downloads.py` verifies and installs them.
  `local/config.py` builds the llama-server command and resolves gateway addresses.
- **Chat Completions and Flusher.** Check `protocol.py` for shared headers and paths,
  `plamo/client.py` for managed requests and retry handling, and `plamo/gateway.py` or
  `hymt/gateway.py` for backend responses. See `plamo/prompt.py` and `hymt/prompt.py` for prompt formatting.
- **Context and glossary.** `history.py` owns the shared local source history.
  `glossary.py` is the only glossary implementation and compiles/matches terms for both gateways.
  The old per-backend artifacts are retained for settings migration/export. For a failed save, trace rollback in
  [config/service.py](livetranslate/config/service.py). Gateway settings live in
  [config/snapshot.py](livetranslate/config/snapshot.py).

## Desktop and OBS

| Feature | Repository paths |
| --- | --- |
| Vue ↔ Tauri ↔ Python | `desktop/src/bridge.js` ↔ `desktop/src-tauri/src/bridge.rs` ↔ `livetranslate/desktop/host.py` |
| Windows, click-through and tray | Under `desktop/src-tauri/src/`, see `windows.rs`, `passthrough.rs` and `tray.rs`. Shared quick actions live in `desktop/src/quick.js`. |
| Setup and settings | `desktop/src/Setup.vue`, `desktop/src/Settings.vue`, `desktop/src/settings/` and `livetranslate/desktop/metadata.py` |
| Overlay and monitoring | Under `desktop/src/`, see `Overlay.vue`, `Monitor.vue`, `LogView.vue` and `geometry.js`. |
| Subtitle layout and timing | `livetranslate/subtitles/lines.py` selects additional target languages; `livetranslate/resources/obs/caption.mjs` owns shared line selection, hold/replacement and auto-hide timing. `desktop/src/Subtitle.vue` and `desktop/src/settings/SubtitlePanel.vue` own the window and settings UI. |
| OBS Browser Source | `livetranslate/desktop/obs.py` serves complete-row snapshots (sequence and clear generation). `livetranslate/resources/obs/overlay.js` renders them with the shared caption timeline. |
| Font policy | `desktop/src/theme.css` owns UI/system/monospace families. `App.vue` applies the saved UI family; `UiText.vue` and `bridge.js` split localized copy from interpolated data. |
| Localization | `desktop/src/strings.json`, `livetranslate/i18n.py` and `livetranslate/resources/locales/` |
| Benchmark vs. changelog | `desktop/src/settings/reports.js` supplies benchmark summaries. `livetranslate/desktop/metadata.py` supplies the GitHub link and loads notes from `livetranslate/resources/changelog/`, the sole editable changelog source (included by the release spec). |

### UI fonts

Fixed interface copy (including labels, buttons, fixed language/menu choices, units,
localized state labels, and bundled reports/notes) inherits the UI family.
Editable values, hardware/model/font names, paths, runtime errors and other variable data
use the system family (`font-system`); logs, timestamps, diagnostic numbers, code and prompt
editors use `font-mono`. For mixed messages use `uiParts(key, values)` with `UiText`;
opaque backend messages use the system family. Validation retains its formatted message
and provides its localization key and values separately. Native Windows menus, dialogs
and tooltips remain system-managed; caption and preview text retain their independent settings.

## Build and verify

- **Development.** `install.bat` sets up Python. `build_ui.bat` builds the desktop executable used by `_start.bat`.
- **Release.** Follow `build_release.bat` → `scripts/build_release.ps1` → `LiveTranslate.spec`.
  Check `scripts/pyi_windows.py` for DLL setup and `livetranslate/bundle_check.py` for `--check-bundle`.
- **Tests.** Run `python -m pytest -q tests` at the root or pass one test file.
  Run `npm test` in `desktop/`. See [tests/README.md](tests/README.md) for dependencies,
  test selection, Rust checks and Windows smoke tests.

## Maintenance rules

Keep this map between roughly 5 and 10 KB. Its purpose is to locate feature
entry points, module responsibilities, and important dependencies across modules.

- Update existing entries in place when features change. Remove stale paths,
  symbols, descriptions, and redundant entries. Add a new entry only when it
  materially improves navigation.
- Use brief paths, key symbols, and dependency directions. Link to the relevant
  source or regression test for details. Avoid duplicating the same information
  in tables, lists, and execution flows.
- Leave algorithms, parameter values, protocol schemas, implementation details,
  migration history, and exhaustive test inventories in their respective source
  files, tests, or dedicated documentation. Include a behavioral invariant only
  when it is necessary to understand a cross-module dependency.
- For every edit, verify the affected paths and symbols against current source.
  Review the diff and file size before finishing. If the map approaches or
  exceeds 10 KB, consolidate related entries and remove obsolete material before
  expanding it further. Keep any necessary exception focused on navigation.

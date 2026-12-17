# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

LiveTranslate is a real-time audio translation system for video players on Windows. It captures system audio via WASAPI loopback, runs speech recognition, and translates via LLM APIs, displaying results in a transparent overlay.

**Current phase**: Phase 0 Python prototype (Phase 1 will be a C++ DirectShow Audio Tap Filter).

## Running

```bat
REM Must use the project venv (system Python lacks dependencies)
.venv\Scripts\python.exe -X "pycache_prefix=%CD%\__pycache__" -m livetranslate
```

Linter: `ruff` (installed globally). Run `python -m ruff check --select F,E,W --ignore E501,E402 livetranslate tests` to lint.

Install scripts (`scripts/install.ps1` and `scripts/bootstrap.ps1` (configured by `scripts/build_release.ps1`)) keep every download off the system drive: pip/uv caches, uv-managed Python, and temp files all live under the project/app folder, and caches are deleted after a successful install.

## Architecture

See [project layout and upgrade guide](docs/project_structure.md). All writable paths are defined by `livetranslate/paths.py`; launch with `run_livetranslate.bat` or the above Python command from the project root. All Python processes launched by the application use the same root bytecode cache directory.

The capture thread forwards PCM to CrispASR over WebSocket. Final recognition results enter the translation and subtitle pipeline.

```
livetranslate/pipeline/controller.py (LiveTranslateApp)
  |-- livetranslate/asr/crispasr.py       CrispASR Realtime WebSocket client
  |-- livetranslate/audio/capture.py     WASAPI loopback via pyaudiowpatch, auto-reconnects on device change
  |-- livetranslate/translation/translator.py        OpenAI-compatible API client, final-response translation, JSON schema, context history
  |-- livetranslate/ui/overlay.py  PyQt6 transparent overlay (2-row header: controls + model/lang combos)
  |-- livetranslate/ui/subtitle_window.py   Standalone subtitle window for OBS capture (outlined text, animations)
  |-- livetranslate/ui/settings/subtitle.py Subtitle window settings UI (grid layout, text line editor)
  |-- livetranslate/ui/settings/panel.py     Settings UI (7 tabs: VAD/ASR, Translation, Style, Subtitle, Benchmark, Transcripts, Changelog)
  |-- livetranslate/ui/dialogs.py           Translation model configuration dialog
  |-- livetranslate/translation/benchmark.py         Translation benchmark (BENCH_SENTENCES, run_benchmark())
  |-- livetranslate/ui/log_window.py        Real-time log viewer
```

### Threading / Process Model

- **Main thread**: Qt event loop (all UI)
- **Capture thread**: Sends 16 kHz PCM frames and updates the audio and server VAD monitors.
- **ASR result thread**: Displays final ASR results and enqueues translation jobs in arrival order.
- **Translation thread**: A single FIFO consumer finishes the primary and additional subtitle translations for each segment before starting the next. Same-language segments are completed in the same queue. Original text remains independent of translation latency. Shutdown drains queued jobs before closing transcripts.
- **Local llama-server**: Uses the configured `--parallel` slot count (default: 1), independently of the single FIFO translation worker.
- **Benchmark**: Models are tested sequentially in its own background thread and ranked by mean full-response latency.
- **CrispASR WebSocket thread**: Sends audio, handles FireRedVAD events, and commits long speech turns.
- **Session boundaries**: Pause, audio source changes, and WebSocket URL edits invalidate results from the previous session.
- Cross-thread UI updates use **Qt signals** (e.g., `add_message_signal`, `update_translation_signal`)

### Configuration

- `livetranslate/resources/config.yaml` - Base configuration (audio, ASR, translation, subtitle defaults)
- `data/user_settings.json` - Runtime settings persisted by control panel (translation models, audio sources, CrispASR URL, and commit duration). Takes priority over config.yaml on load.
- `data/plamo_source_history.txt` - PLaMo source-only session history. The first line stores the context count; the remaining lines are cleared on PLaMo activation and after the translation queue drains on exit. Activation creates a missing file using the committed context count. Only canonical application paths are used; previous layouts are not read or migrated.

- `data/glossary.json` - Generated PLaMo glossary; created when needed from the committed glossary source.
- `__pycache__/` - Central Python bytecode cache (mirrors source paths to avoid collisions). Use the startup command with `-X pycache_prefix` so even interpreter-startup imports are redirected. Existing cache directories can be deleted with the application stopped.

### Model Config

The local model selector includes PLaMo 3 Translate 0.8B, 2B and 8B (Q4_K_M). All three use the `plamo3` prompt profile, the same sampling defaults and server launch flags; custom sampling overrides remain per model.

The four local Hy-MT3 models (1.8B and 7B, each Q8_0/Q4_K_M) share the `hymt3` prompt profile and existing Hy-MT3 sampling defaults. Sampling overrides are keyed by model size (`Hy-MT3-1.8B` and `Hy-MT3-7B`), not quantization. PLaMo settings remain independent per model.

Each model in `data/user_settings.json` has: `name`, `api_base`, `api_key`, `model`, `proxy` ("none"/"system"/custom URL), and optional per-model flags:

- `no_system_role` (bool): OpenAI-compatible API only; merges system prompt into user message without disabling source-only history
- `thinking_style` (str, default "auto"): How to disable reasoning for thinking models — providers use incompatible request shapes (issue #38). Values: `auto` (heuristic: DeepSeek/GLM/Volcano Ark/Zhipu endpoints → nested style; official OpenAI/xAI/Anthropic endpoints → send nothing, they reject unknown params; otherwise Qwen style), `deepseek` (`{"thinking": {"type": "disabled"}}`), `qwen` (`{"enable_thinking": false}`), `vllm` (`{"chat_template_kwargs": {"enable_thinking": false}}`), `openai` (`{"reasoning_effort": "none"}`), `off` (send nothing — non-thinking models, LM Studio, Ollama /v1). `translator.resolve_thinking_style()`/`thinking_disable_body()` are the single source of truth. An empty completion with completion_tokens > 0 logs a "thinking burned the budget" warning
- `json_response` (bool, default False): Uses `response_format={"type": "json_schema"}` with schema `{"t": "string"}` for structured output
- `context_turns` (int, default 0): Number of recent raw ASR source segments to use as reference context (no translated text). OpenAI-compatible APIs use a labeled user-message context block; PLaMo uses the gateway PFML3 context field; Hy-MT3 does not use history. Zero explicitly disables history.
- `input_price`/`output_price` (float, per 1M tokens): Token pricing for cost estimation displayed in MonitorBar
- `overrides` (dict, optional): Per-request OpenAI chat-completion params that override defaults — supported keys `temperature`, `top_p`, `max_tokens`, `frequency_penalty`, `presence_penalty`, `seed`. Only keys present in the dict are sent; absent keys fall back to constructor defaults (temperature/max_tokens) or are omitted entirely (others)
- `extra_body` (dict, optional): Provider-specific params (e.g. `thinking`, `thinking_budget`, `reasoning_effort`) merged into the request's `extra_body`. Explicit values override the automatic thinking-control parameters
- Proxy handling: `proxy="none"` uses `httpx.Client(trust_env=False)` to bypass system proxy; `proxy="system"` uses default httpx behavior (env vars)
- `Translator._build_request_kwargs()` is the single assembly point — it injects `overrides`, merges `extra_body` with thinking-control parameters, and stamps `response_format` for `json_response`. The sole translation path (`translate` → `_translate_sync`) goes through it and always sends `stream=False`
- ModelEditDialog "Advanced Parameters" group uses `[Override] checkbox + value widget` pattern — unchecked rows don't write to the `overrides` dict. `extra_body` is a multi-line JSON text field validated on OK
- Editing the active model is staged; Confirm emits `model_changed` when appropriate

### Subtitle Window (livetranslate/ui/subtitle_window.py)

Standalone transparent window for OBS capture, separate from the main overlay:
- `SubtitleWindow`: Frameless, transparent, middle-click draggable, auto-hides after timeout, default position (100, 100)
- `_SubtitleTextWidget`: QPainterPath-based outlined text rendering per line, with automatic word-wrap and entry/exit animations
- Text rendered to cached QPixmap; animations only blit the cached image (no per-frame path rendering)
- Each line has independent font, color, outline, alignment, animation settings
- Long text auto-wraps at punctuation/word boundaries, expanding widget height for multiple lines
- `desired_height()` returns height based on wrapped line count (never 0), preventing window collapse when empty
- Window height animates smoothly (150ms OutCubic) when wrap count changes, keeping vertical center stable
- Animation order: exit animation → height change → entry animation
- Settings UI in `livetranslate/ui/settings/subtitle.py`: grid layout, text lines as list with double-click edit dialog

### Overlay UI (livetranslate/ui/overlay.py)

DragHandle is a 2-row header bar:
- **Row 1**: Draggable title + action buttons (Hide, Subtitle, Paused/Running, Clear, Full/Compact, Settings, Quit)
- **Row 2**: Checkboxes (Click-through, Top-most, Auto-scroll, Taskbar) + Model combo + Target Language combo

MonitorBar displays: ASR device, client CPU/RAM usage, ASR/TL counts, token usage with cost estimation (¥/$ based on UI language).

Style system:
- `DEFAULT_STYLE` and `STYLE_PRESETS` defined in `livetranslate/ui/overlay.py` — 14 presets including terminal themes (Dracula, Nord, Monokai, Solarized, Gruvbox, Tokyo Night, Catppuccin, One Dark, Everforest, Kanagawa)
- Default style is high-contrast (pure black background, white translation text, 14pt)
- Original and translation text have independent `font_family` fields (`original_font_family`, `translation_font_family`)
- `SubtitleOverlay.apply_style(style)` updates container/header backgrounds, window opacity, and rebuilds all message HTML
- Style dict stored in `data/user_settings.json` under `"style"` key; forwarded via `settings_changed` signal → `livetranslate/pipeline/controller.py` → `overlay.apply_style()`

Key overlay features:
- **Top-most**: Toggles `WindowStaysOnTopHint`; requires `setWindowFlags()` + `show()` to take effect
- **Click-through**: Uses Win32 `WS_EX_TRANSPARENT` on the scroll area while keeping header interactive
- **Auto-scroll**: Controls whether new messages/translations auto-scroll to bottom
- **Model combo**: Populated from `data/user_settings.json` models list; switching emits `model_switch_requested` signal
- **Target Language combo**: Emits `target_language_changed`; synced from settings on startup
- **Compact mode animation**: Toggles between full and minimumHeight with 200ms size animation; uses `frameGeometry()` for actual window size to avoid Windows MINMAXINFO mismatch; skips animation when height difference < 10px
- **Position persistence**: `moveEvent`/`resizeEvent` with 500ms debounce save `overlay_x/y/w/h` to `data/user_settings.json`; restored on startup
- **Reset positions**: `reset_positions` signal from ControlPanel; subtitle window → (100, 100), overlay → bottom-right of screen

### Settings UX

- **Confirm-only settings**: Settings controls edit a draft; Confirm merges draft changes into committed settings. Closing or hiding without Confirm discards the draft.
- **Prompt edits**: Prompt changes are staged in the same draft and take effect only on Confirm.
- **High-DPI fit (issue #39)**: `livetranslate/ui/dialogs.py` provides `available_screen_height()` and `make_scroll_area()` (a content-sized QScrollArea subclass that bypasses QScrollArea's 36x24 font-height sizeHint cap). ControlPanel tabs, ModelEditDialog content, and SubtitleSettingsDialog are wrapped in scroll areas, and window heights are clamped to the screen's availableGeometry so action buttons stay reachable at 150%+ scaling.
- **QDoubleSpinBox precision**: All float values `round()` to 2 decimal places on save to avoid floating-point drift (e.g. `0.9999999999999992`).

### Startup Flow

1. Read `config.yaml` and any saved settings.
2. On first launch, prompt for the translation API configuration.
3. Create the UI, apply settings, and start the CrispASR client and audio capture.

### Key Patterns

- Deferred initialization applies settings via `QTimer.singleShot(100)` after the UI is shown.
- `make_openai_client()` in `livetranslate/translation/translator.py` is the single shared function for proxy-aware OpenAI client creation (used by both translator and benchmark)
- `create_app_icon()` in `livetranslate/pipeline/controller.py` generates the app icon; set globally via `app.setWindowIcon()` so all windows inherit it
- Settings log output (`_apply_settings`) filters out `models` and `system_prompt` to avoid leaking API keys
- `Translator` defaults to 10s timeout via `make_openai_client()` to prevent API calls from hanging indefinitely
- Log window is created at startup but hidden; shown via tray menu "Show Log"
- Audio chunk duration is 32 ms (512 samples at 16 kHz).
- Settings file uses atomic write (write to `.tmp` then `os.replace`) to prevent corruption on crash
- `Translator._build_system_prompt` catches format errors in user prompt templates, falls back to the current profile default
- Translation prompt presets: `PROMPT_PRESETS` in `livetranslate/translation/translator.py` (default/esports/anime), selectable via control panel combo
- `translate()` waits for the complete response; ASR results are commit-only. The FIFO worker publishes each complete translation once.
- Overlay UI: `update_translation_signal` → `ChatMessage.set_translation()`; no incremental translation updates.
- `RepetitionError` raised when model output contains repetition loops (pattern length 8+); caught in `_translate_primary`, shows user-facing warning
- Changelog: `livetranslate/resources/changelog/{lang}.md` files rendered as HTML in Settings → Changelog tab via `_load_latest_changelog()`

## Language & Style

- Respond in Chinese
- Code comments in English only where critical
- Commit messages without Co-Authored-By

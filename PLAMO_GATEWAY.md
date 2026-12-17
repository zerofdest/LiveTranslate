# PLaMo 3 local translation gateway

Select any local PLaMo 3 model (0.8B, 2B, or 8B) and launch LiveTranslate
through its existing `start.bat`. The configured port is now the local
Google-style endpoint, not the raw llama.cpp server port. The launcher opens
the endpoint in the existing llama.cpp terminal tab and starts the model on a
separate automatically selected loopback port. No separate bridge script or
batch conversion is required. Hy-MT3 and OpenAI-compatible API settings retain
their previous request paths.

## Requests and source history

LiveTranslate sends an HTTP/1.0 POST to
`http://127.0.0.1:<configured-port>/translate` with a UTF-8 URL-encoded form
containing only `q`, `sl`, and `tl`. The gateway also accepts GET query
parameters and compatible JSON/form fields from other clients.

The existing serial translation worker writes `plamo_source_history.txt` next
to the application before making any request for each accepted ASR segment.
Internal line breaks are replaced with spaces so each record uses one line.
The file is reset on each launcher-managed PLaMo application start:

```text
2
First previous source
Second previous source
Current source
```

The first line is the configured context count. The file records every accepted
segment, even if translation fails or the language is the same. Additional
subtitle target languages reuse the original record. A context count of zero
disables context inclusion, not source recording. Changing the count updates
the first line before the next translation. The gateway compares the last
complete line exactly with the request text; only on a match does it insert up
to N preceding lines, excluding the current source. A missing or invalid file
or mismatched last line means no history. The file contains source transcripts
in plain text; delete it when not needed. It is intended for one running
LiveTranslate instance in each application directory.

## Glossary

The PLaMo local settings include an optional glossary path. Use a UTF-8 text
file (UTF-8 BOM is accepted) with one comma-separated source term and target
term per line:

```text
# Example entries
ぶいすぽ,VSPO!
一ノ瀬うるは,一之瀨烏爾哈
```

Blank lines and lines beginning with # after optional whitespace are ignored.
Exactly two nonempty fields are required; embedded commas and inline comments
are not supported. Relative paths resolve from the application directory.
A valid file is converted to the batch-script-compatible array of objects
in `glossary.json` next to the application when a changed glossary path is
confirmed in the settings UI. The gateway loads the compiled JSON only when
the saved glossary revision changes; it never opens, validates, or converts
the source text file during translation. It matches the longest nonoverlapping
terms using the reference bridge's normalization and exact-match priority.
An invalid or unreadable source at confirmation displays an error and disables
the entire glossary, even if an older generated JSON remains on disk. An empty
path disables the glossary. Use **Open Folder** to open the directory containing
the selected source file. Use **Update** after editing the file (even when its
path has not changed). Update stages a forced refresh. Press **Confirm** to validate the text,
regenerate the JSON and commit the new revision together with other pending
settings. The next translation uses the new glossary; an invalid confirmed
update disables it instead of reusing old entries. Closing Settings without
Confirm discards the staged update. Editing the file without clicking Update
does not refresh it automatically.
Old settings with no prepared glossary revision are
migrated once by the launcher before starting the application. Do not use the
generated JSON itself as input.

## Inference

The gateway reads `translation_prompts.plamo3` from the committed
`user_settings.json` on every translation request. Leave this prompt empty
unless a context description is known to improve translation. The prompt is
literal context text, not a template; language placeholders are not expanded.
The sanitized prompt is placed before verified source history in the PFML3
context field, separated by one newline when both are nonempty. If either
is empty, no extra separator is inserted. The optional glossary remains a
separate PFML field followed by input and output. The Google-style request
still carries only the source text and language codes; a caller cannot
override the saved prompt. The gateway alone handles language-code aliases and sanitizes PFML
control tokens from external text fields. Unknown source language codes omit
the input language key; an unsupported target code produces HTTP 400.

It sends the raw PFML prompt to the private llama-server /v1/completions with
the structural stop tokens. PFML already starts with its explicit
`<|plamo:bos|>` token, so the launcher adds
`--override-kv tokenizer.ggml.add_bos_token=bool:false` to the private PLaMo
server only. This prevents a second automatic BOS without modifying the
GGUF model or affecting other translation backends. Sampling settings come from the existing
llama-server launch configuration. The old PLaMo chat-template translation
path is not used.

### Terminal diagnostics

The llama.cpp Terminal tab now prints an identifying request number and the
complete, exact PFML3 prompt before each backend completion request. This
includes the original input, language codes, configured context, selected
history, and matched glossary entries, when present. The prompt is not
reformatted, so its original whitespace is preserved.

After the completion response, it prints `prompt_tokens`, `completion_tokens`
and `total_tokens` from the backend usage object, falling back to the sum of
prompt and completion tokens if the total is absent. Unreported counts are
displayed as `N/A`. Retries print their own prompt and token statistics, followed
by request totals across both attempts. Diagnostics are printed to the existing
terminal only. Successful translations retain the same text and usage fields.

### Overlay diagnostics

A backend completion with `finish_reason=length` keeps any partial translation
and reports a display-only error. An empty translation still gets one retry;
if both attempts return empty text, the original source is returned and an
error is reported. These responses include an optional `warnings` array
separate from `sentences` and `usage`. LiveTranslate displays those messages in
the Overlay only; subtitle text, transcript output, and copied/exported
translations are unchanged. Other finish reasons still return HTTP 502 and
use the existing Overlay error handling. Additional subtitle target diagnostics
are labelled by language in the Overlay.

Run the headless gateway tests with:

```cmd
python -m unittest discover -s tests -p "test_plamo_google_gateway.py" -v
```


## Confirm and discard settings

Settings edits are isolated from the active configuration. General, model,
prompt, local translation, glossary, overlay, subtitle and transcript changes
only take effect after successful Confirm. Closing or hiding Settings without
Confirm discards all edits, including reset requests, and reopening restores
the committed values. Explicit quick controls outside Settings (such as
changing a target language or moving a window) continue to operate immediately.
Downloads and other explicit file operations are not undone on cancellation.

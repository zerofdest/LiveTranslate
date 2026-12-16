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
path has not changed). Update validates the text again, regenerates the JSON,
and immediately saves a new glossary revision without applying other pending
settings or restarting llama-server. The next translation uses the new glossary;
an invalid update disables it instead of reusing old entries. Editing the file
without clicking Update does not refresh it automatically.
Old settings with no prepared glossary revision are
migrated once by the launcher before starting the application. Do not use the
generated JSON itself as input.

## Inference

The gateway reads the locally saved PLaMo prompt and constructs PFML with BOS,
dataset, context (prompt + verified history), optional glossary, input, and
output. The gateway alone handles language-code aliases and sanitizes PFML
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
terminal only; the Google request and response formats are unchanged.

Run the headless gateway tests with:

```cmd
python -m unittest discover -s tests -p "test_plamo_google_gateway.py" -v
```

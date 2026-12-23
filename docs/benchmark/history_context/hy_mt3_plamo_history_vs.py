from __future__ import annotations

import argparse
import csv
import json
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError, URLError

LLAMA_SERVER_EXE = Path(r"I:\llama.cpp\llama-server.exe")
PLAMO_MODEL_FILE = Path(r"I:\_models\plamo-3-translate-2b-Q4_K_M.gguf")
HY_MODEL_FILE = Path(r"I:\_models\Hy-MT3-1.8B-Q8_0.gguf")
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "history_context.ja.txt"
CTX_SIZE = 768
N_PREDICT = 384
SOURCE_LANG = "ja"
TARGET_LANG = "zh-hant"
TAG, MSG, KEY, VAL = (f"<|plamo:{x}|>" for x in ("tag", "msg", "key", "val"))
STOP = [TAG, "<|plamo:bos|>"]
HISTORY_SIZE = 3
MODES = ("hy_mt3", "plamo")
HY_SAMPLING = {
    "temperature": 0.700, "top_p": 0.600, "top_k": 20,
    "min_p": 0.000, "repeat_penalty": 1.050,
}
SKIPPED = "[SKIPPED: PROMPT TOO LONG]"


def load_lines(path):
    rows = []
    total_lines = 0
    with path.open(encoding="utf-8-sig") as f:
        for line_no, line in enumerate(f, 1):
            total_lines = line_no
            source = line.rstrip("\r\n")
            if not source.strip():
                continue
            if "<|plamo:" in source:
                raise ValueError(f"PFML3 control marker in source: {path}:{line_no}")
            rows.append(dict(segment_id=len(rows) + 1, line_no=line_no, source=source))
    if not rows:
        raise ValueError(f"No non-empty source lines: {path}")
    return rows, total_lines


def element(name, body, lang=None):
    return TAG + name + (KEY + "lang" + VAL + lang if lang else "") + MSG + body


def make_plamo_prompt(current, history):
    # Preserve the original source_only PFML3 format exactly.
    p = element("dataset", "translation")
    if history:
        p += element("context", "\n".join(h["source"] for h in history))
    return p + element("input", current, SOURCE_LANG) + element("output", "", TARGET_LANG)


def make_hy_prompt(current, history):
    background = "\n".join(h["source"] for h in history)

    return (
        f"[Background Information]\n{background}\n\n"
        "Please translate the following Japanese text into Traditional Chinese, "
        "taking the provided background information into consideration.\n"
        "Note that you must ONLY output the translated result without any additional explanation.\n\n"
        f"[Source Text]\n{current}"
    )


class ContextSizeError(RuntimeError):
    pass


class Client:
    def __init__(self, port, timeout):
        self.base = f"http://127.0.0.1:{port}"
        self.opener = build_opener(ProxyHandler({}))
        self.timeout = timeout

    def request(self, route, body=None, timeout=None):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = Request(self.base + route, data=data, headers={"Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=timeout or self.timeout) as res:
                return json.load(res)
        except HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                error = json.loads(raw).get("error", {})
            except (ValueError, AttributeError):
                error = {}
            if route in ("/completion", "/chat/completions") and isinstance(error, dict) and error.get("type") == "exceed_context_size_error":
                raise ContextSizeError(f"{route}: HTTP {e.code}: {raw}") from e
            raise RuntimeError(f"{route}: HTTP {e.code}: {raw}") from e

    def tokenize(self, prompt):
        result = self.request("/tokenize", {"content": prompt, "add_special": True, "parse_special": True})
        tokens = result["tokens"]
        if not tokens or not all(isinstance(t, int) for t in tokens):
            raise RuntimeError("Unexpected /tokenize response.")
        return tokens

    def complete_plamo(self, tokens, seed):
        start = time.perf_counter()
        result = self.request("/completion", {
            "prompt": tokens, "n_predict": N_PREDICT, "temperature": 0,
            "seed": seed, "cache_prompt": False, "stream": False, "stop": STOP,
        })
        ms = (time.perf_counter() - start) * 1000
        raw = result["content"]
        if not isinstance(raw, str):
            raise RuntimeError("Unexpected completion content.")
        # Strip only trailing protocol markers; retain any other anomalous text for evaluation.
        text = raw.strip()
        for marker in STOP:
            if text.endswith(marker):
                text = text[:-len(marker)].rstrip()
        stop = result.get("stop_type") or result.get("finish_reason")
        if not stop:
            stop = "limit" if result.get("stopped_limit") else "word" if result.get("stopped_word") else "eos" if result.get("stopped_eos") else "unknown"
        timings = result.get("timings", {})
        return dict(translation=text, raw_translation=raw, elapsed_ms=ms,
                    prompt_ms=timings.get("prompt_ms"), generation_ms=timings.get("predicted_ms"),
                    generated_tokens=result.get("tokens_predicted", timings.get("predicted_n")),
                    cache_tokens=timings.get("cache_n"), stop_type=stop,
                    truncated=bool(result.get("truncated", False)), empty=not text,
                    protocol_error="<|plamo:" in text)


    def complete_hy(self, prompt, seed):
        start = time.perf_counter()
        # The chat endpoint applies the GGUF's own chat template.
        result = self.request("/chat/completions", {
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": N_PREDICT, "seed": seed, **HY_SAMPLING,
            "cache_prompt": False, "stream": False,
        })
        ms = (time.perf_counter() - start) * 1000
        choice = result["choices"][0]
        raw = choice["message"]["content"]
        if not isinstance(raw, str):
            raise RuntimeError("Unexpected chat completion content.")
        text = raw.strip()
        usage = result.get("usage", {})
        timings = result.get("timings", {})
        stop = choice.get("finish_reason") or "unknown"
        return dict(translation=text, raw_translation=raw, elapsed_ms=ms,
                    prompt_tokens=usage.get("prompt_tokens"),
                    prompt_ms=timings.get("prompt_ms"),
                    generation_ms=timings.get("predicted_ms"),
                    generated_tokens=usage.get("completion_tokens", timings.get("predicted_n")),
                    cache_tokens=timings.get("cache_n"), stop_type=stop,
                    truncated=bool(result.get("truncated", False)),
                    empty=not text, protocol_error=False)


def server_command(args, mode, port):
    model = args.hy_model if mode == "hy_mt3" else args.plamo_model
    cmd = [str(args.server.resolve()), "--model", str(model.resolve()),
           "--host", "127.0.0.1", "--port", str(port), "--parallel", "1",
           "--n-gpu-layers", str(args.gpu_layers), "--ctx-size", str(CTX_SIZE),
           "--n-predict", str(N_PREDICT), "--no-prefill-assistant",
           "--cache-ram", "0", "--no-context-shift"]
    if mode == "hy_mt3":
        cmd += ["--temp", "0.700", "--top-p", "0.600", "--top-k", "20",
                "--min-p", "0.000", "--repeat-penalty", "1.050", "--jinja"]
    else:
        cmd += ["--temp", "0"]
    return cmd


def wait_ready(client, proc):
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited with code {proc.returncode}.")
        try:
            if client.request("/health", timeout=2).get("status") == "ok":
                return
        except (RuntimeError, URLError, TimeoutError, OSError):
            pass
        time.sleep(0.5)
    raise TimeoutError("llama-server did not become ready.")


def prepare_server(mode, client, proc, seed):
    wait_ready(client, proc)
    history = [{"source": "昨日は雨でした。"}]
    if mode == "hy_mt3":
        warm = client.complete_hy(make_hy_prompt("今日はいい天気です。", history), seed)
    else:
        marker_ids = {}
        for marker in (TAG, MSG, KEY, VAL, "<|plamo:bos|>"):
            plain = client.request("/tokenize", {"content": marker, "add_special": False, "parse_special": False})["tokens"]
            special = client.request("/tokenize", {"content": marker, "add_special": False, "parse_special": True})["tokens"]
            print(f"[{mode}] PFML3 {marker}: parse_special=False {plain}; parse_special=True {special}", flush=True)
            if len(special) != 1 or not isinstance(special[0], int):
                raise RuntimeError(f"[{mode}] PFML3 marker {marker} did not tokenize to one token: {special!r}")
            marker_ids[marker] = special[0]
        if len(set(marker_ids.values())) != len(marker_ids):
            raise RuntimeError(f"[{mode}] PFML3 markers do not have distinct token IDs: {marker_ids}")
        warm = client.complete_plamo(client.tokenize(make_plamo_prompt("今日はいい天気です。", history)), seed)
    if warm["empty"] or warm["protocol_error"] or warm["truncated"] or warm["stop_type"] in ("limit", "length"):
        raise RuntimeError(f"[{mode}] Invalid warm-up response: {warm}")
    print(f"[{mode}] Warm-up translation: {warm['translation']}", flush=True)


def run_mode(mode, client, args, rows):
    results = []
    for i, r in enumerate(rows):
        # Measure the entire translation task for both models, not just
        # the final generation HTTP request. Exclude logging and file export.
        started = time.perf_counter()
        h = rows[max(0, i - HISTORY_SIZE):i]
        prompt_tokens = None
        tokenize_ms = None  # Hy-MT3 tokenizes internally in its chat request.
        request_started = None
        request_ms = None
        try:
            if mode == "hy_mt3":
                prompt = make_hy_prompt(r["source"], h)
                request_started = time.perf_counter()
                res = client.complete_hy(prompt, args.seed)
            else:
                prompt = make_plamo_prompt(r["source"], h)
                tokenize_started = time.perf_counter()
                tokens = client.tokenize(prompt)
                tokenize_ms = (time.perf_counter() - tokenize_started) * 1000
                prompt_tokens = len(tokens)
                request_started = time.perf_counter()
                res = client.complete_plamo(tokens, args.seed)
            request_ms = res["elapsed_ms"]  # Preserve the previous HTTP-only metric.
        except ContextSizeError as e:
            if request_started is not None:
                request_ms = (time.perf_counter() - request_started) * 1000
            res = dict(translation=SKIPPED, raw_translation=None,
                       prompt_ms=None, generation_ms=None, generated_tokens=None,
                       cache_tokens=None, stop_type="prompt_context_overflow",
                       truncated=False, empty=False, protocol_error=False,
                       error=str(e))

        # Freeze end-to-end timing before bookkeeping, printing or exporting.
        res["elapsed_ms"] = (time.perf_counter() - started) * 1000
        res["request_ms"] = request_ms
        res["tokenize_ms"] = tokenize_ms
        if "prompt_tokens" not in res:
            res["prompt_tokens"] = prompt_tokens
        overflow = res["truncated"] or res["stop_type"] in (
            "prompt_context_overflow", "context_limit", "context_length", "context_full",
            "context_size", "context_length_exceeded")
        length_stop = res["stop_type"] in ("limit", "length")
        results.append(dict(**res, history_segments=len(h),
                            context_exhausted=overflow, output_limit=length_stop and not overflow))
        request_info = f"{request_ms:.1f} ms" if request_ms is not None else "n/a"
        tokenize_info = f"{tokenize_ms:.1f} ms" if tokenize_ms is not None else "internal/n/a"
        print(f"[{mode}] [{i+1}/{len(rows)}] line {r['line_no']}: "
              f"history={len(h)}, total={res['elapsed_ms']:.1f} ms, "
              f"request={request_info}, tokenize={tokenize_info}, stop={res['stop_type']}", flush=True)
    return results


def flat(text):
    return " ".join(text.splitlines())


def export_results(args, rows, mode_results):
    for mode in MODES:
        if len(mode_results[mode]) != len(rows):
            raise RuntimeError(f"Incomplete results for {mode}.")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = ["line_no", "segment_id", "status", "source", "mode", "translation", "history_segments", "prompt_tokens", "elapsed_ms", "request_ms", "tokenize_ms", "prompt_ms", "generation_ms", "generated_tokens", "stop_type", "empty", "protocol_error", "context_exhausted", "output_limit", "error"]
    with (args.out / "comparison.jsonl").open("w", encoding="utf-8", newline="\n") as comparison, \
         (args.out / "results.csv").open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for i, r in enumerate(rows):
            details = {mode: mode_results[mode][i] for mode in MODES}
            record = dict(**r, previous_sources=[x["source"] for x in rows[max(0, i-HISTORY_SIZE):i]],
                          history_segments=min(i, HISTORY_SIZE),
                          **{mode: flat(details[mode]["translation"]) for mode in MODES})
            comparison.write(json.dumps(record, ensure_ascii=False) + "\n")
            for mode, values in details.items():
                status = ("context_exhausted" if values["context_exhausted"] else
                          "output_limit" if values["output_limit"] else
                          "protocol_error" if values["protocol_error"] else
                          "empty" if values["empty"] else "ok")
                writer.writerow(dict(**r, status=status, mode=mode, **values))


def check_ports(ports):
    # Test port availability before launching a server.
    sockets = []
    try:
        for port in ports:
            sock = socket.socket()
            sockets.append(sock)
            try:
                sock.bind(("127.0.0.1", port))
            except OSError as e:
                raise RuntimeError(f"Port {port} is unavailable. Choose another --port.") from e
    finally:
        for sock in sockets:
            sock.close()


def stop_servers(processes):
    # Ensure the model process exits before the next model is loaded.
    for proc in processes.values():
        if proc.poll() is None:
            proc.terminate()
    for proc in processes.values():
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def main():
    parser = argparse.ArgumentParser(description="Hy-MT3 vs PLaMo 3: sequential source-only history=3 comparison")
    parser.add_argument("--server", type=Path, default=LLAMA_SERVER_EXE)
    parser.add_argument("--hy-model", type=Path, default=HY_MODEL_FILE)
    parser.add_argument("--plamo-model", type=Path, default=PLAMO_MODEL_FILE)
    parser.add_argument("--data", type=Path, default=DATA_FILE)
    parser.add_argument("--out", type=Path, default=BASE_DIR / "results_hy_mt3_plamo_history_vs")
    parser.add_argument("--port", type=int, default=18082, help="Hy-MT3 port; PLaMo uses the next port")
    parser.add_argument("--gpu-layers", type=int, default=99)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--inspect", action="store_true", help="Inspect input text without starting a server")
    args = parser.parse_args()
    if not 1 <= args.port <= 65534:
        parser.error("--port must be between 1 and 65534.")
    rows, total_lines = load_lines(args.data)
    print(f"Input: {args.data.resolve()}; lines: {total_lines}; translation segments: {len(rows)}; blank lines: {total_lines-len(rows)}")
    print(f"Context: {CTX_SIZE}; max generation: {N_PREDICT}; history: {HISTORY_SIZE}; no retries or history resets", flush=True)
    print(f"Translation: {SOURCE_LANG} -> {TARGET_LANG}; order: {', '.join(MODES)}", flush=True)
    print(f"Hy-MT3 sampling: {HY_SAMPLING}; PLaMo temperature: 0", flush=True)
    if args.inspect:
        return
    for p in (args.server, args.hy_model, args.plamo_model):
        if not p.is_file():
            raise FileNotFoundError(p)

    mode_results = {}
    start = time.perf_counter()
    check_ports([args.port, args.port + 1])
    for offset, mode in enumerate(MODES):
        port = args.port + offset
        cmd = server_command(args, mode, port)
        print(f"[{mode}] Starting server: {subprocess.list2cmdline(cmd)}", flush=True)
        proc = subprocess.Popen(cmd, cwd=args.server.resolve().parent,
                                stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        try:
            client = Client(port, args.timeout)
            prepare_server(mode, client, proc, args.seed)
            mode_results[mode] = run_mode(mode, client, args, rows)
            print(f"[{mode}] Completed {len(mode_results[mode])} segments.", flush=True)
        finally:
            stop_servers({mode: proc})
    print(f"Total sequential inference time: {time.perf_counter()-start:.2f} s", flush=True)
    export_results(args, rows, mode_results)
    print(f"Saved comparison.jsonl and results.csv to {args.out.resolve()}", flush=True)


if __name__ == "__main__":
    # Keep Japanese/Chinese log output usable in Windows consoles and redirected files.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()

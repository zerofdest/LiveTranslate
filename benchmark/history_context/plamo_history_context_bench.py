from __future__ import annotations

import argparse
import csv
import json
import random
import socket
import statistics
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler
from urllib.error import HTTPError, URLError

LLAMA_SERVER_EXE = Path(r"I:\llama.cpp\llama-server.exe")
GGUF_MODEL_FILE = Path(r"I:\_models\plamo-3-translate-2b-Q4_K_M.gguf")
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "history_context.ja.txt"
CTX_SIZE = 768
N_PREDICT = 384
SOURCE_LANG = "ja"
TARGET_LANG = "zh-hant"
TAG, MSG, KEY, VAL = (f"<|plamo:{x}|>" for x in ("tag", "msg", "key", "val"))
STOP = [TAG, "<|plamo:bos|>"]
MODES = ("baseline", "source_only", "bilingual_context", "translation_history")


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


def make_prompt(mode, current, history):
    # History is chronological; generated translations are isolated by mode.
    p = element("dataset", "translation")
    if mode == "source_only" and history:
        p += element("context", "\n".join(h["source"] for h in history))
    elif mode == "bilingual_context" and history:
        p += element("context", "\n\n".join(h["source"] + "\n" + h["outputs"][mode] for h in history))
    elif mode == "translation_history":
        for h in history:
            target = h["outputs"][mode]
            p += element("input", h["source"], SOURCE_LANG) + element("output", target, TARGET_LANG)
    return p + element("input", current, SOURCE_LANG) + element("output", "", TARGET_LANG)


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
            if route == "/completion" and isinstance(error, dict) and error.get("type") == "exceed_context_size_error":
                raise ContextSizeError(f"{route}: HTTP {e.code}: {raw}") from e
            raise RuntimeError(f"{route}: HTTP {e.code}: {raw}") from e

    def tokenize(self, prompt):
        result = self.request("/tokenize", {"content": prompt, "add_special": True, "parse_special": True})
        tokens = result["tokens"]
        if not tokens or not all(isinstance(t, int) for t in tokens):
            raise RuntimeError("Unexpected /tokenize response.")
        return tokens

    def complete(self, tokens, seed):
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


def server_command(args):
    return [str(args.server.resolve()), "--model", str(args.model.resolve()),
            "--host", "127.0.0.1", "--port", str(args.port), "--parallel", "1",
            "--n-gpu-layers", str(args.gpu_layers), "--ctx-size", str(CTX_SIZE),
            "--n-predict", str(N_PREDICT), "--no-prefill-assistant", "--temp", "0",
            "--cache-ram", "0", "--no-context-shift"]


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


def update_history(history, record, max_history):
    # Reset all modes together after a failed line to avoid contaminated history.
    details = record["modes"]
    if record["status"] != "ok" or any(
        d["protocol_error"] or d["context_exhausted"] or d["output_limit"] or d["empty"]
        for d in details.values()
    ):
        history.clear()
    else:
        history.append(dict(segment_id=record["segment_id"], source=record["source"],
                            outputs={m: d["translation"] for m, d in details.items()}))
        del history[:-max_history]


def run_lines(client, args, rows):
    history = []
    for r in rows:
        seg = r["segment_id"]
        line_no = r["line_no"]
        current = r["source"]
        base = client.tokenize(make_prompt("baseline", current, []))
        base_n = len(base)
        attempts = {mode: [] for mode in args.modes}
        order = list(args.modes)
        random.Random(f"{args.seed}:{seg}").shuffle(order)
        details = {}

        def attempt(mode, h):
            prompt = make_prompt(mode, current, h)
            tokens = base if not h else client.tokenize(prompt)
            started = time.perf_counter()
            try:
                res = client.complete(tokens, args.seed)
            except ContextSizeError:
                attempts[mode].append(dict(reason="prompt_context_overflow",
                    elapsed_ms=(time.perf_counter()-started)*1000))
                return None, True
            overflow = res["truncated"] or res["stop_type"] in ("context_limit", "context_length", "context_full", "context_size", "context_length_exceeded")
            length_stop = res["stop_type"] in ("limit", "length")
            reason = "generation_context_overflow" if overflow else "generation_length_limit" if length_stop else res["stop_type"]
            attempts[mode].append(dict(reason=reason, elapsed_ms=res["elapsed_ms"]))
            result = dict(**res, prompt_tokens=len(tokens),
                          history_tokens=len(tokens)-base_n, history_segments=len(h),
                          context_exhausted=overflow,
                          output_limit=length_stop and not overflow)
            return result, overflow or length_stop

        # Baseline has no removable history. If its prompt is rejected, all
        # modes would also fail without history, so skip the whole segment.
        baseline, _ = attempt("baseline", [])
        if baseline is None:
            record = dict(**r, status="skipped_prompt_too_long", modes={},
                          previous_sources=[x["source"] for x in history],
                          available_history_segments=len(history))
            update_history(history, record, args.history)
            print(f"  line {line_no}: skipped (server rejected {base_n} prompt tokens)", flush=True)
            yield record
            continue
        details["baseline"] = baseline
        context_modes = [m for m in order if m != "baseline"]
        window = history[-args.history:]
        if args.policy == "matched":
            h = window[:]
            while context_modes:
                trial = {}
                retry = False
                for mode in context_modes:
                    result, retry_needed = attempt(mode, h)
                    if retry_needed and h:
                        retry = True
                        break
                    if result is None:
                        raise RuntimeError(f"Server rejected empty-history prompt after accepting baseline: {line_no}:{mode}")
                    trial[mode] = result
                if retry:
                    print(f"  line {line_no}: {mode} {attempts[mode][-1]['reason']}; matched history {len(h)} -> {len(h)-1}", flush=True)
                    h = h[1:]
                else:
                    details.update(trial)
                    break
        else:
            for mode in context_modes:
                h = window[:]
                while True:
                    result, retry_needed = attempt(mode, h)
                    if retry_needed and h:
                        print(f"  line {line_no}: {mode} {attempts[mode][-1]['reason']}; history {len(h)} -> {len(h)-1}", flush=True)
                        h = h[1:]
                        continue
                    if result is None:
                        raise RuntimeError(f"Server rejected empty-history prompt after accepting baseline: {line_no}:{mode}")
                    details[mode] = result
                    break
        for mode, result in details.items():
            result["retry_count"] = len(attempts[mode])-1
            result["context_overflow_attempts"] = sum(a["reason"] in ("prompt_context_overflow", "generation_context_overflow") for a in attempts[mode])
            result["length_limit_attempts"] = sum(a["reason"] == "generation_length_limit" for a in attempts[mode])
            result["total_attempt_elapsed_ms"] = sum(a["elapsed_ms"] for a in attempts[mode])
        record = dict(**r, status="ok", modes=details,
                      previous_sources=[x["source"] for x in window],
                      available_history_segments=len(history))
        hist_counts = "/".join(str(details[m]["history_segments"]) for m in args.modes)
        print(f"  [{seg}/{len(rows)}] line {line_no}: history={hist_counts}; " + ", ".join(f"{m}={details[m]['total_attempt_elapsed_ms']:.0f} ms ({details[m]['retry_count']} retries)" for m in args.modes), flush=True)
        update_history(history, record, args.history)
        yield record


def average(vals):
    vals = [v for v in vals if v is not None]
    return statistics.mean(vals) if vals else None


def p95(vals):
    vals = sorted(v for v in vals if v is not None)
    return vals[max(0, (95 * len(vals) + 99) // 100 - 1)] if vals else None


def summarize(args, rows):
    valid = [r for r in rows if r["status"] == "ok"]
    context_modes = [m for m in args.modes if m != "baseline"]
    # All modes have actual history for the context-eligible subset.
    eligible = [r for r in valid if context_modes and all(r["modes"][m]["history_segments"] > 0 for m in context_modes)]
    report = dict(total_segments=len(rows), completed=len(valid), skipped=len(rows)-len(valid),
                  context_eligible=len(eligible), subsets={})
    subsets = {"all": valid, "context_eligible": eligible}
    for name, subset in subsets.items():
        s = dict(segments=len(subset), modes={})
        for mode in args.modes:
            vals = [r["modes"][mode] for r in subset]
            info = dict(mean_prompt_tokens=average([v["prompt_tokens"] for v in vals]),
                        mean_history_tokens=average([v["history_tokens"] for v in vals]),
                        mean_history_segments=average([v["history_segments"] for v in vals]),
                        mean_elapsed_ms=average([v["elapsed_ms"] for v in vals]),
                        mean_total_attempt_elapsed_ms=average([v["total_attempt_elapsed_ms"] for v in vals]),
                        p95_total_attempt_elapsed_ms=p95([v["total_attempt_elapsed_ms"] for v in vals]),
                        retries=sum(v["retry_count"] for v in vals),
                        context_overflow_attempts=sum(v["context_overflow_attempts"] for v in vals),
                        length_limit_attempts=sum(v["length_limit_attempts"] for v in vals),
                        context_exhausted=sum(v["context_exhausted"] for v in vals),
                        output_limit=sum(v["output_limit"] for v in vals),
                        p95_elapsed_ms=p95([v["elapsed_ms"] for v in vals]),
                        mean_prompt_ms=average([v["prompt_ms"] for v in vals]),
                        mean_generation_ms=average([v["generation_ms"] for v in vals]),
                        mean_generated_tokens=average([v["generated_tokens"] for v in vals]),
                        stop_types=dict(Counter(v["stop_type"] for v in vals)),
                        empty=sum(v["empty"] for v in vals), protocol_errors=sum(v["protocol_error"] for v in vals),
                        unchanged_vs_baseline=sum(r["modes"][mode]["translation"] == r["modes"]["baseline"]["translation"] for r in subset))
            s["modes"][mode] = info
        report["subsets"][name] = s
    (args.out / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)


def export_results(args, rows):
    # One record per non-empty input segment; history counts reflect final attempts.
    with (args.out / "comparison.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            details = r["modes"]
            record = dict(segment_id=r["segment_id"], line_no=r["line_no"],
                          status=r["status"], source=r["source"],
                          previous_sources=r["previous_sources"],
                          available_history_segments=r["available_history_segments"],
                          **{f"history_{m}": details[m]["history_segments"] if m in details else None
                             for m in MODES},
                          **{m: " ".join(details[m]["translation"].splitlines())
                             if m in details else "[SKIPPED: PROMPT TOO LONG]"
                             for m in MODES})
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    fields = ["line_no", "segment_id", "status", "source", "mode", "translation", "history_segments", "prompt_tokens", "history_tokens", "elapsed_ms", "prompt_ms", "generation_ms", "generated_tokens", "stop_type", "empty", "protocol_error", "context_exhausted", "output_limit", "retry_count", "context_overflow_attempts", "length_limit_attempts", "total_attempt_elapsed_ms"]
    with (args.out / "results.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            if not r["modes"]:
                writer.writerow(r)
            for m, values in r["modes"].items():
                writer.writerow(dict(**r, mode=m, **values))


def main():
    parser = argparse.ArgumentParser(description="PLaMo 3 line-by-line causal context benchmark")
    parser.add_argument("--server", type=Path, default=LLAMA_SERVER_EXE)
    parser.add_argument("--model", type=Path, default=GGUF_MODEL_FILE)
    parser.add_argument("--data", type=Path, default=DATA_FILE)
    parser.add_argument("--out", type=Path, default=BASE_DIR / "results_4history_strategies_vs")
    parser.add_argument("--port", type=int, default=18082)
    parser.add_argument("--gpu-layers", type=int, default=99)
    parser.add_argument("--history", type=int, default=3, help="Maximum previous segments")
    parser.add_argument("--policy", choices=("matched", "independent"), default="matched")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--inspect", action="store_true", help="Inspect input text without starting the server")
    args = parser.parse_args()
    args.modes = MODES
    if args.history < 1:
        parser.error("Positive --history is required.")
    rows, total_lines = load_lines(args.data)
    print(f"Input: {args.data.resolve()}; lines: {total_lines}; translation segments: {len(rows)}; blank lines: {total_lines-len(rows)}")
    print(f"Context: {CTX_SIZE}; max generation: {N_PREDICT}; history: {args.history}; server-driven length/context retries", flush=True)
    print(f"Translation: {SOURCE_LANG} -> {TARGET_LANG}; modes: {', '.join(MODES)}", flush=True)
    if args.inspect:
        return
    for p in (args.server, args.model):
        if not p.is_file():
            raise FileNotFoundError(p)
    args.out.mkdir(parents=True, exist_ok=True)
    command = server_command(args)
    with socket.socket() as sock:
        try:
            sock.bind(("127.0.0.1", args.port))
        except OSError as e:
            raise RuntimeError(f"Port {args.port} is already in use. Choose --port.") from e
    client = Client(args.port, args.timeout)
    proc = subprocess.Popen(command, cwd=args.server.resolve().parent,
                            stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    try:
        wait_ready(client, proc)
        # USER_DEFINED tokens can be recognized even with parse_special=False.
        # Only require each PFML3 marker to map to its own single token.
        marker_ids = {}
        for marker in (TAG, MSG, KEY, VAL, "<|plamo:bos|>"):
            plain = client.request("/tokenize", {"content": marker, "add_special": False, "parse_special": False})["tokens"]
            special = client.request("/tokenize", {"content": marker, "add_special": False, "parse_special": True})["tokens"]
            print(f"PFML3 {marker}: parse_special=False {plain}; parse_special=True {special}", flush=True)
            if len(special) != 1 or not isinstance(special[0], int):
                raise RuntimeError(f"PFML3 marker {marker} did not tokenize to one token: {special!r}")
            marker_ids[marker] = special[0]
        if len(set(marker_ids.values())) != len(marker_ids):
            raise RuntimeError(f"PFML3 markers do not have distinct token IDs: {marker_ids}")
        warm = client.complete(client.tokenize(make_prompt("baseline", "今日はいい天気です。", [])), args.seed)
        if warm["empty"] or warm["protocol_error"] or warm["truncated"]:
            raise RuntimeError(f"Invalid warm-up response: {warm}")
        print(f"Warm-up translation: {warm['translation']}", flush=True)
        print(f"Starting serial inference: {len(rows)} segments", flush=True)
        all_rows = list(run_lines(client, args, rows))
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
    export_results(args, all_rows)
    summarize(args, all_rows)
    print(f"Saved results.csv, comparison.jsonl and summary.json to {args.out.resolve()}", flush=True)


if __name__ == "__main__":
    # Keep Japanese/Chinese log output usable in Windows consoles and redirected files.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()

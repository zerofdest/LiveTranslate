from __future__ import annotations

import argparse
import csv
import json
import socket
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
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
HISTORIES = {"baseline": 0, "source_only_h3": 3, "source_only_h6": 6, "source_only_h8": 8}
MODES = tuple(HISTORIES)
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


def make_prompt(current, history):
    # Preserve the original source_only PFML3 format exactly.
    p = element("dataset", "translation")
    if history:
        p += element("context", "\n".join(h["source"] for h in history))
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


def server_command(args, port):
    return [str(args.server.resolve()), "--model", str(args.model.resolve()),
            "--host", "127.0.0.1", "--port", str(port), "--parallel", "1",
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


def prepare_server(mode, client, proc, seed):
    wait_ready(client, proc)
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
    history = [{"source": "昨日は雨でした。"}] if HISTORIES[mode] else []
    warm = client.complete(client.tokenize(make_prompt("今日はいい天気です。", history)), seed)
    if warm["empty"] or warm["protocol_error"] or warm["truncated"]:
        raise RuntimeError(f"[{mode}] Invalid warm-up response: {warm}")
    print(f"[{mode}] Warm-up translation: {warm['translation']}", flush=True)


def run_mode(mode, client, args, rows):
    # Each mode uses its own process and walks the input independently.
    results = []
    for i, r in enumerate(rows):
        h = rows[max(0, i - HISTORIES[mode]):i]
        prompt = make_prompt(r["source"], h)
        tokens = client.tokenize(prompt)
        started = time.perf_counter()
        try:
            res = client.complete(tokens, args.seed)
        except ContextSizeError as e:
            # Record the rejection once; never shorten history or retry.
            res = dict(translation=SKIPPED, raw_translation=None,
                       elapsed_ms=(time.perf_counter()-started)*1000,
                       prompt_ms=None, generation_ms=None, generated_tokens=None,
                       cache_tokens=None, stop_type="prompt_context_overflow",
                       truncated=False, empty=False, protocol_error=False,
                       error=str(e))
        overflow = res["truncated"] or res["stop_type"] in (
            "prompt_context_overflow", "context_limit", "context_length", "context_full",
            "context_size", "context_length_exceeded")
        length_stop = res["stop_type"] in ("limit", "length")
        results.append(dict(**res, prompt_tokens=len(tokens), history_segments=len(h),
                            context_exhausted=overflow, output_limit=length_stop and not overflow))
        print(f"[{mode}] [{i+1}/{len(rows)}] line {r['line_no']}: "
              f"history={len(h)}, {res['elapsed_ms']:.0f} ms, stop={res['stop_type']}", flush=True)
    return results


def flat(text):
    return " ".join(text.splitlines())


def export_results(args, rows, mode_results):
    for mode in MODES:
        if len(mode_results[mode]) != len(rows):
            raise RuntimeError(f"Incomplete results for {mode}.")
    args.out.mkdir(parents=True, exist_ok=True)
    fields = ["line_no", "segment_id", "status", "source", "mode", "translation", "history_segments", "prompt_tokens", "history_tokens", "elapsed_ms", "prompt_ms", "generation_ms", "generated_tokens", "stop_type", "empty", "protocol_error", "context_exhausted", "output_limit", "error"]
    with (args.out / "comparison.jsonl").open("w", encoding="utf-8", newline="\n") as comparison, \
         (args.out / "results.csv").open("w", encoding="utf-8-sig", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for i, r in enumerate(rows):
            details = {mode: mode_results[mode][i] for mode in MODES}
            record = dict(**r, previous_sources=[x["source"] for x in rows[max(0, i-8):i]],
                          history_h3=details["source_only_h3"]["history_segments"],
                          history_h6=details["source_only_h6"]["history_segments"],
                          history_h8=details["source_only_h8"]["history_segments"],
                          **{mode: flat(details[mode]["translation"]) for mode in MODES})
            comparison.write(json.dumps(record, ensure_ascii=False) + "\n")
            base_n = details["baseline"]["prompt_tokens"]
            for mode, values in details.items():
                writer.writerow(dict(**r, status="ok", mode=mode, **values,
                                     history_tokens=values["prompt_tokens"]-base_n))


def check_ports(ports):
    # Reserve all four ports during validation; release before launching servers.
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
    # Signal all processes before waiting for any one of them.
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
    parser = argparse.ArgumentParser(description="PLaMo 3 source-only history comparison with four independent servers")
    parser.add_argument("--server", type=Path, default=LLAMA_SERVER_EXE)
    parser.add_argument("--model", type=Path, default=GGUF_MODEL_FILE)
    parser.add_argument("--data", type=Path, default=DATA_FILE)
    parser.add_argument("--out", type=Path, default=BASE_DIR / "results_source_only_history_vs")
    parser.add_argument("--port", type=int, default=18082, help="First of four consecutive server ports")
    parser.add_argument("--gpu-layers", type=int, default=99)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--inspect", action="store_true", help="Inspect input text without starting the servers")
    args = parser.parse_args()
    if not 1 <= args.port <= 65532:
        parser.error("--port must be between 1 and 65532 to allow four consecutive ports.")
    rows, total_lines = load_lines(args.data)
    print(f"Input: {args.data.resolve()}; lines: {total_lines}; translation segments: {len(rows)}; blank lines: {total_lines-len(rows)}")
    print(f"Context: {CTX_SIZE}; max generation: {N_PREDICT}; history: 0, 3, 6 and 8; no retries or history resets", flush=True)
    print(f"Translation: {SOURCE_LANG} -> {TARGET_LANG}; modes: {', '.join(MODES)}", flush=True)
    ports = {mode: args.port + i for i, mode in enumerate(MODES)}
    print("Server ports: " + ", ".join(f"{mode}={port}" for mode, port in ports.items()), flush=True)
    if args.inspect:
        return
    for p in (args.server, args.model):
        if not p.is_file():
            raise FileNotFoundError(p)
    check_ports(ports.values())
    processes, clients, mode_results = {}, {}, {}
    pool = ThreadPoolExecutor(max_workers=len(MODES))
    try:
        # Launch all four processes before waiting for readiness or starting inference.
        for mode, port in ports.items():
            processes[mode] = subprocess.Popen(server_command(args, port), cwd=args.server.resolve().parent,
                                               stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            clients[mode] = Client(port, args.timeout)
            print(f"[{mode}] Started llama-server: port={port}, pid={processes[mode].pid}", flush=True)
        preparations = {pool.submit(prepare_server, mode, clients[mode], processes[mode], args.seed): mode for mode in MODES}
        for future in as_completed(preparations):
            future.result()
        print("All four servers are ready. Starting parallel inference.", flush=True)
        start = time.perf_counter()
        futures = {pool.submit(run_mode, mode, clients[mode], args, rows): mode for mode in MODES}
        for future in as_completed(futures):
            mode = futures[future]
            mode_results[mode] = future.result()
            print(f"[{mode}] Completed {len(mode_results[mode])} segments.", flush=True)
        print(f"Total parallel inference time: {time.perf_counter()-start:.2f} s", flush=True)
    finally:
        # Stop HTTP servers before joining workers so a failed run cannot leave servers running.
        stop_servers(processes)
        pool.shutdown(wait=True, cancel_futures=True)
    export_results(args, rows, mode_results)
    print(f"Saved comparison.jsonl and results.csv to {args.out.resolve()}", flush=True)


if __name__ == "__main__":
    # Keep Japanese/Chinese log output usable in Windows consoles and redirected files.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()

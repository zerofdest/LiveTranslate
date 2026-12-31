"""A/B replay of PLaMo #1446 with no history and no description.

py plamo_empty_context.py
py plamo_empty_context.py --plan
py plamo_empty_context.py --audit plamo_empty_context_pairs.csv

Only H0 (empty field) and OMIT (field absent) are tested.
Three rounds by default. No warm-up requests, retries or early stops.
Python 3.10+ standard library. Live runs start a local llama.cpp process.
"""

import argparse
import csv
import json
import os
import secrets
import socket
import subprocess
import time
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
from pathlib import Path, PureWindowsPath
from statistics import median

EXE = Path(r"I:\llama.cpp\llama.exe")
MODEL = Path(r"I:\_models\plamo-3-translate-2b-Q4_K_M.gguf")
HOST = "127.0.0.1"
TAG, MSG, BOS = "<|plamo:tag|>", "<|plamo:msg|>", "<|plamo:bos|>"
EMPTY = TAG + "context" + MSG
PREFIX = BOS + TAG + "dataset" + MSG + "translation"
# Verbatim test data. Only H0 versus OMIT is varied within a pair.
SOURCE = "\u3053\u306e\u30e9\u30a4\u30d5\u3044\u3064\u3082\u30ae\u30ea\u30ae\u30ea\u3084\u307f\u3064\u304d\u306b\u306a\u3063\u3066\u304f\u65e5\u306b\u65e5\u306b\u30af\u30ea\u30c6\u30a3\u30ab\u30eb\u30d2\u30e9\u30b9\u30c8\u30ab\u30c4\u30ad\u30c3\u30c8\u666e\u901a\u306b\u30ab\u30c4\u30ad\u30e0\u30ea\u30c0\u30c3\u30c4\u3059\u308b\u30b9\u30d4\u30fc\u30c9\u30d3\u30fc\u30c1\u306a\u307b\u3069\u306b\u30d3\u30c3\u30c8\u3057\u3068\u3051\u30d3\u30c3\u30c8\u30b8\u30e7\u30fc"
ARMS = ("H0", "OMIT")


def digest(text):
    return sha256(text.encode("utf-8")).hexdigest()


def request(arm, model):
    if arm not in ARMS:
        raise ValueError("Unknown arm")
    parts = [PREFIX, EMPTY if arm == "H0" else ""]
    parts += [
        TAG,
        "input<|plamo:key|>lang<|plamo:val|>ja",
        MSG,
        SOURCE,
        TAG,
        "output<|plamo:key|>lang<|plamo:val|>zh-hant",
        MSG,
    ]
    body = {
        "model": model,
        "prompt": "".join(parts),
        "stop": [TAG, BOS],
        "cache_prompt": False,
    }
    return body


def check_pair(left, right):
    if (
        not left["prompt"].startswith(PREFIX + EMPTY)
        or left["prompt"].count(EMPTY) != 1
    ):
        raise ValueError("H0 must have exactly one empty context field")
    if (
        EMPTY in right["prompt"]
        or dict(left, prompt=left["prompt"].replace(EMPTY, "", 1)) != right
    ):
        raise ValueError("Unexpected difference between H0 and OMIT")


def detect(text):
    """Return the longest qualifying exact run and earliest trigger. Positions start at 1."""
    best = {"long_loop": 0, "first_hit": "", "unit": "", "copies": 0, "start_char": ""}
    longest = 0
    same = [0] * 33
    for i, ch in enumerate(text):
        for p in range(1, min(i, 32) + 1):
            same[p] = same[p] + 1 if ch == text[i - p] else 0
            n = same[p] + p
            if n < 5 * p or n % p:
                continue
            u = text[i + 1 - p : i + 1]
            chars = [c for c in u if c.isalnum()]
            if len(set(chars)) < 2 or len(chars) * (n // p) < 20:
                continue
            if n > longest:
                longest = n
                best.update(
                    long_loop=1,
                    first_hit=best["first_hit"] or i + 1,
                    unit=u,
                    copies=n // p,
                    start_char=i + 2 - n,
                )
    return best


def measure(batch, number, run, arm, body, response, wall_ms):
    if body != request(arm, body["model"]):
        raise ValueError("Request mismatch")
    choice = response["choices"][0]
    text = choice["text"]
    timing, usage = response["timings"], response["usage"]
    if not text.strip() or choice["finish_reason"] not in ("stop", "length"):
        raise ValueError("Missing text or unexpected finish reason")
    if (
        timing.get("cache_n") != 0
        or timing.get("prompt_n") != usage["prompt_tokens"]
        or usage.get("prompt_tokens_details", {}).get("cached_tokens", 0) != 0
    ):
        raise ValueError("Full prefill was not confirmed. Inspect raw responses.")
    if timing.get("predicted_n") != usage["completion_tokens"] or response.get(
        "truncated"
    ):
        raise ValueError("Truncation or unexpected token counts")
    return dict(
        batch=batch,
        request_id=number,
        run=run,
        arm=arm,
        prompt_tokens=usage["prompt_tokens"],
        cache_n=timing["cache_n"],
        completion_tokens=usage["completion_tokens"],
        finish=choice["finish_reason"],
        wall_ms=wall_ms,
        prefill_ms=timing["prompt_ms"],
        decode_ms=timing["predicted_ms"],
        **detect(text),
        build=response.get("system_fingerprint", "unknown"),
        model=body["model"],
        prompt_sha256=digest(body["prompt"]),
        output_sha256=digest(text),
        prompt=body["prompt"],
        output=text,
    )


def rounded(v):
    return str(Decimal(str(v)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def summarize(rows):
    grouped = defaultdict(dict)
    for r in rows:
        k = (r["batch"], int(r["run"]))
        if r["arm"] in grouped[k]:
            raise ValueError(f"Duplicate arm: {k}")
        body = request(r["arm"], r["model"])
        if r["prompt"] != body["prompt"] or digest(r["prompt"]) != r["prompt_sha256"]:
            raise ValueError(f"Prompt mismatch: {k}")
        if digest(r["output"]) != r["output_sha256"] or not r["output"].strip():
            raise ValueError(f"Output mismatch: {k}")
        if any(str(r[name]) != str(val) for name, val in detect(r["output"]).items()):
            raise ValueError(f"Loop annotation mismatch: {k}")
        if int(r["cache_n"]) or r["finish"] not in ("stop", "length"):
            raise ValueError(f"Unconfirmed full prefill or finish: {k}")
        grouped[k][r["arm"]] = r
    if not grouped:
        raise ValueError("No pairs to summarize")
    pairs = []
    for (batch, run), pair in grouped.items():
        if set(pair) != set(ARMS):
            raise ValueError(f"Incomplete pair: {batch} round {run}")
        a, b = [pair[arm] for arm in ARMS]
        check_pair(*(request(arm, pair[arm]["model"]) for arm in ARMS))
        if (
            a["build"] != b["build"]
            or int(a["prompt_tokens"]) - int(b["prompt_tokens"]) != 3
        ):
            raise ValueError("Mixed builds or unexpected input token difference")
        pairs.append((a, b))
    if len({(r["model"], r["build"]) for r in rows}) != 1:
        raise ValueError("Mixed model or build across rows")
    row = {"pairs": len(pairs)}
    for arm, items in zip(ARMS, zip(*pairs)):
        row[arm + "_loops"] = sum(int(i["long_loop"]) for i in items)
        row[arm + "_stop"] = sum(i["finish"] == "stop" for i in items)
        row[arm + "_median_tokens"] = median(int(i["completion_tokens"]) for i in items)
        row[arm + "_median_ms"] = rounded(
            median(Decimal(str(i["wall_ms"])) for i in items)
        )
        row[arm + "_unique_outputs"] = len({i["output_sha256"] for i in items})
    row["loop_to_clear"] = sum(
        int(a["long_loop"]) > int(b["long_loop"]) for a, b in pairs
    )
    row["clear_to_loop"] = sum(
        int(a["long_loop"]) < int(b["long_loop"]) for a, b in pairs
    )
    row["paired_saved_ms"] = rounded(
        median(
            Decimal(str(a["wall_ms"])) - Decimal(str(b["wall_ms"])) for a, b in pairs
        )
    )
    return [row]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def call(port, key, path, body=None):
    conn = HTTPConnection(HOST, port, timeout=2 if path == "/health" else 120)
    payload = (
        None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
    )
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    t0 = time.perf_counter()
    try:
        conn.request("GET" if body is None else "POST", path, payload, headers)
        with conn.getresponse() as r:
            if r.status != 200:
                raise RuntimeError(f"HTTP {r.status} on {path}: {r.read(300)!r}")
            data = json.loads(r.read())
            return data, round(1000 * (time.perf_counter() - t0), 2)
    finally:
        conn.close()


@contextmanager
def server(exe, model, out):
    with socket.socket() as sock:
        sock.bind((HOST, 0))
        port = sock.getsockname()[1]
    cmd = [str(exe)] + ([] if exe.stem.lower() == "llama-server" else ["serve"])
    cmd += [
        "-m",
        str(model),
        "--host",
        HOST,
        "--ctx-size",
        "768",
        "--n-predict",
        "384",
        "--parallel",
        "1",
        "--port",
        str(port),
        "--cache-ram",
        "0",
        "--temp",
        "0.0",
        "--jinja",
        "--no-prefill-assistant",
        "--alias",
        model.name,
        "--override-kv",
        "tokenizer.ggml.add_bos_token=bool:false",
    ]
    save(out / "command.json", cmd)
    key = secrets.token_hex(24)
    with (out / "server.log").open("wb") as log:
        proc = subprocess.Popen(
            cmd,
            cwd=exe.parent,
            env=dict(os.environ, LLAMA_API_KEY=key),
            stdout=log,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
        )
        try:
            deadline = time.monotonic() + 120
            while proc.poll() is None and time.monotonic() < deadline:
                try:
                    call(port, key, "/health")
                    break
                except (OSError, HTTPException, RuntimeError, ValueError):
                    time.sleep(0.25)
            else:
                raise RuntimeError("Server startup failed. Inspect server.log.")
            props, _ = call(port, key, "/props")
            save(
                out / "props.json",
                {
                    k: props.get(k)
                    for k in (
                        "build_info",
                        "model_alias",
                        "total_slots",
                        "default_generation_settings",
                    )
                },
            )
            settings = props.get("default_generation_settings", {})
            if (
                settings.get("params", {}).get("temperature") != 0
                or settings.get("n_ctx") != 768
                or props.get("total_slots") != 1
            ):
                raise RuntimeError(
                    "Expected temperature 0, context size 768, and one slot. See props.json."
                )
            yield port, key
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def schedule(runs, model):
    bodies = {arm: request(arm, model) for arm in ARMS}
    check_pair(bodies["H0"], bodies["OMIT"])
    return [
        {"run": n, "arm": arm, "body": bodies[arm]}
        for n in range(1, runs + 1)
        for arm in (ARMS if n % 2 else ARMS[::-1])
    ]


def main():
    ap = argparse.ArgumentParser(description="Compare empty vs omitted PFML3 context.")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "--plan", action="store_true", help="Save the exact plan without inference."
    )
    mode.add_argument(
        "--audit",
        type=Path,
        help="Check the exported CSV and recompute summaries offline.",
    )
    ap.add_argument(
        "--runs", type=int, default=3, help="Number of H0/OMIT pairs (default: 3)."
    )
    ap.add_argument("--exe", type=Path, default=EXE)
    ap.add_argument("--model", type=Path, default=MODEL)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = ap.parse_args()
    if not 1 <= args.runs <= 100:
        ap.error("Use 1 to 100 rounds")
    if not (args.audit or args.plan):
        for path in (args.exe, args.model):
            if not path.is_file():
                ap.error(f"File not found: {path}")
    out = args.out.resolve() / datetime.now().strftime("empty_context_%Y%m%d_%H%M%S_%f")
    out.mkdir(parents=True)
    print("Output:", out)
    rows = []
    if args.audit:
        with args.audit.open(encoding="utf-8-sig", newline="") as f:
            rows = [
                r
                for r in csv.DictReader(f)
                if r.get("condition", "none") == "none"
                and r.get("transport", "http") == "http"
            ]
        print(
            "Audit only. Checking saved prompts, output hashes, loop labels and pair completeness."
        )
    else:
        tasks = schedule(args.runs, PureWindowsPath(args.model.name).name)
        save(out / "plan.json", tasks)
        print("Inference requests:", len(tasks))
        if args.plan:
            return
        with server(args.exe.resolve(), args.model.resolve(), out) as (port, key):
            for i, t in enumerate(tasks, 1):
                body = t["body"]
                data, ms = call(port, key, "/v1/completions", body)
                save(
                    out / f"{i:03d}_{t['arm']}.json",
                    {"request": body, "response": data, "wall_ms": ms},
                )
                r = measure("live", i, t["run"], t["arm"], body, data, ms)
                rows.append(r)
                print(
                    f"[{i}/{len(tasks)}] {t['arm']}  {r['finish']}  "
                    f"{r['completion_tokens']} tokens  loop={r['long_loop']}  {ms} ms",
                    flush=True,
                )
        write_csv(out / "results.csv", rows)
    summary = summarize(rows)
    write_csv(out / "summary.csv", summary)
    for r in summary:
        print(
            f"{r['pairs']} pairs  "
            f"loops H0 -> OMIT: {r['H0_loops']} -> {r['OMIT_loops']}  "
            f"median ms: {r['H0_median_ms']} -> {r['OMIT_median_ms']}"
        )
    print(
        "Check full translations manually. A stop does not establish translation accuracy."
    )


if __name__ == "__main__":
    main()

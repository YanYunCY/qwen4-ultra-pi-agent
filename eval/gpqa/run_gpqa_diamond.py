#!/usr/bin/env python3
"""
Standalone GPQA-Diamond evaluator for local Qwen4-35B-A3B (Strata OpenAI-compatible API).
Bypasses Pi Agent completely — sends pure zero-shot GPQA-Diamond prompts directly to
http://127.0.0.1:11439/v1/chat/completions with official Qwen4 Thinking sampling parameters.

Official Qwen4-35B-A3B Thinking parameters:
  reasoning_effort=xhigh, temperature=1.0, top_p=0.95, top_k=20, min_p=0.0,
  presence_penalty=0.0, repetition_penalty=1.0, max_tokens=65536 (within 98,304 ctx).
"""

from __future__ import annotations

import argparse
import csv
import ctypes
import json
import random
import re
import sys
import time
from collections import defaultdict, deque
from pathlib import Path

import httpx

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

DEFAULT_API_BASE = "http://127.0.0.1:11439/v1"
DEFAULT_API_KEY = "local-qwen4"
DEFAULT_MODEL = "qwen4-35b-a3b"
DEFAULT_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = DEFAULT_DIR / "gpqa_diamond.csv"

PROMPT_TEMPLATE = """Answer the following multiple choice question. The last line of your response should be of the following format: 'Answer: $LETTER' (without quotes) where LETTER is one of ABCD. Think step by step before answering.

{question}

A) {A}
B) {B}
C) {C}
D) {D}"""


def set_console_title(title: str) -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.kernel32.SetConsoleTitleW(title)
        except Exception:
            pass


def ensure_dataset(csv_path: Path) -> Path:
    if csv_path.exists() and csv_path.stat().st_size > 1000:
        return csv_path
    from huggingface_hub import hf_hub_download

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    downloaded = hf_hub_download(
        repo_id="Idavidrein/gpqa",
        filename="gpqa_diamond.csv",
        repo_type="dataset",
        local_dir=str(csv_path.parent),
    )
    return Path(downloaded)


def load_questions(csv_path: Path, seed: int) -> list[dict]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    questions = []
    for idx, row in enumerate(rows):
        q_text = (row.get("Question") or "").strip()
        correct = (row.get("Correct Answer") or "").strip()
        incorrects = [
            (row.get("Incorrect Answer 1") or "").strip(),
            (row.get("Incorrect Answer 2") or "").strip(),
            (row.get("Incorrect Answer 3") or "").strip(),
        ]
        options = [correct] + incorrects
        rng = random.Random(seed * 10000 + idx)
        order = [0, 1, 2, 3]
        rng.shuffle(order)
        letters = ["A", "B", "C", "D"]
        shuffled = {letters[i]: options[order[i]] for i in range(4)}
        gold_letter = letters[order.index(0)]
        questions.append(
            {
                "idx": idx,
                "record_id": (row.get("Record ID") or f"q{idx}").strip(),
                "domain": (row.get("High-level domain") or "Unknown").strip(),
                "subdomain": (row.get("Subdomain") or "Unknown").strip(),
                "question": q_text,
                "options": shuffled,
                "gold": gold_letter,
            }
        )
    return questions


def extract_answer(text: str) -> str | None:
    if not text:
        return None
    cleaned = text.strip()
    patterns = [
        r"(?i)Answer\s*[:：]\s*\*{0,2}\s*\$?\s*\(?([A-D])\)?\s*\$?\s*\*{0,2}",
        r"(?i)final\s+answer\s*(?:is)?\s*[:：]?\s*\*{0,2}\s*\(?([A-D])\)?\*{0,2}",
        r"\\boxed\{\s*(?:\\text\{)?\s*([A-D])\s*\}?\s*\}",
        r"(?i)答案\s*[:：为是]?\s*\*{0,2}\s*\(?([A-D])\)?\*{0,2}",
    ]
    for pat in patterns:
        matches = re.findall(pat, cleaned)
        if matches:
            return matches[-1].upper()

    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip()]
    if lines:
        m = re.match(r"^\*{0,2}\(?([A-D])\)?\.?\*{0,2}$", lines[-1])
        if m:
            return m.group(1).upper()
    return None


def stream_completion(
    client: httpx.Client,
    api_base: str,
    api_key: str,
    model: str,
    prompt: str,
    effort: str,
    max_tokens: int,
    show_text: bool,
    title_prefix: str,
) -> dict:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 1.0,
        "top_p": 0.95,
        "top_k": 20,
        "min_p": 0.0,
        "presence_penalty": 0.0,
        "repetition_penalty": 1.0,
        "max_tokens": max_tokens,
        "stream": True,
        "stream_options": {"include_usage": True},
        "reasoning_effort": effort,
        "chat_template_kwargs": {
            "enable_thinking": effort != "none",
            "reasoning_effort": effort,
        },
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    t0 = time.perf_counter()
    first_tok_t = None
    reasoning_parts: list[str] = []
    content_parts: list[str] = []
    finish_reason = None
    usage = None
    chunk_count = 0
    in_content = False
    last_status_t = t0
    recent_ticks: deque[tuple[float, int]] = deque()

    with client.stream(
        "POST",
        f"{api_base.rstrip('/')}/chat/completions",
        headers=headers,
        json=payload,
        timeout=httpx.Timeout(connect=60.0, read=2400.0, write=30.0, pool=30.0),
    ) as resp:
        resp.raise_for_status()
        for raw_line in resp.iter_lines():
            if not raw_line or not raw_line.startswith("data:"):
                continue
            data = raw_line[5:].strip()
            if data == "[DONE]":
                break
            try:
                obj = json.loads(data)
            except json.JSONDecodeError:
                continue
            if obj.get("usage"):
                usage = obj["usage"]
            choices = obj.get("choices") or []
            if not choices:
                continue
            ch = choices[0]
            if ch.get("finish_reason"):
                finish_reason = ch["finish_reason"]
            delta = ch.get("delta") or {}
            rc = delta.get("reasoning_content")
            ct = delta.get("content")
            got_piece = False
            if rc:
                if first_tok_t is None:
                    first_tok_t = time.perf_counter()
                reasoning_parts.append(rc)
                chunk_count += 1
                got_piece = True
                if show_text:
                    sys.stdout.write(rc)
                    sys.stdout.flush()
            if ct:
                if first_tok_t is None:
                    first_tok_t = time.perf_counter()
                if show_text and not in_content:
                    sys.stdout.write("\n--- [ANSWER] ---\n")
                    sys.stdout.flush()
                in_content = True
                content_parts.append(ct)
                chunk_count += 1
                got_piece = True
                if show_text:
                    sys.stdout.write(ct)
                    sys.stdout.flush()

            now = time.perf_counter()
            if got_piece:
                recent_ticks.append((now, chunk_count))
                while recent_ticks and (now - recent_ticks[0][0]) > 5.0:
                    recent_ticks.popleft()

            if (now - last_status_t) >= 0.5:
                elapsed = now - t0
                gen_elapsed = max(now - (first_tok_t or t0), 0.1)
                avg_tps = chunk_count / gen_elapsed
                if len(recent_ticks) >= 2 and (recent_ticks[-1][0] - recent_ticks[0][0]) >= 0.4:
                    inst_tps = (recent_ticks[-1][1] - recent_ticks[0][1]) / (recent_ticks[-1][0] - recent_ticks[0][0])
                else:
                    inst_tps = avg_tps
                phase = "Answering" if in_content else ("Thinking" if first_tok_t else "Loading/Prefill")
                set_console_title(f"{title_prefix} | {phase} {chunk_count} tok | {inst_tps:.1f} tok/s")
                if not show_text:
                    r_chars = sum(len(x) for x in reasoning_parts)
                    c_chars = sum(len(x) for x in content_parts)
                    sys.stdout.write(
                        f"\r    [{phase:<15}] {elapsed:6.1f}s | {chunk_count:5d} tok | now {inst_tps:5.1f} tok/s (avg {avg_tps:5.1f}) | think={r_chars}ch ans={c_chars}ch   "
                    )
                    sys.stdout.flush()
                last_status_t = now

    if not show_text:
        sys.stdout.write("\r" + " " * 112 + "\r")
        sys.stdout.flush()
    else:
        sys.stdout.write("\n")
        sys.stdout.flush()

    elapsed = time.perf_counter() - t0
    ttft = (first_tok_t - t0) if first_tok_t else elapsed
    gen_time = max(elapsed - ttft, 0.05)

    reasoning = "".join(reasoning_parts)
    content = "".join(content_parts)
    comp_tokens = (usage or {}).get("completion_tokens") or chunk_count
    prompt_tokens = (usage or {}).get("prompt_tokens") or 0
    reasoning_tokens = ((usage or {}).get("completion_tokens_details") or {}).get("reasoning_tokens")
    tok_s = comp_tokens / gen_time if comp_tokens else 0.0

    return {
        "reasoning": reasoning,
        "content": content,
        "finish_reason": finish_reason,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": comp_tokens,
        "reasoning_tokens": reasoning_tokens,
        "elapsed_s": round(elapsed, 2),
        "ttft_s": round(ttft, 2),
        "tok_s": round(tok_s, 1),
    }


def write_report(report_path: Path, results: list[dict], total_target: int, effort: str, seed: int, max_tokens: int) -> None:
    done = len(results)
    if done == 0:
        return
    correct = sum(1 for r in results if r["correct"])
    truncated = sum(1 for r in results if r.get("finish_reason") == "length")
    no_extract = sum(1 for r in results if r.get("pred") is None)
    acc = correct / done * 100.0
    avg_s = sum(r["elapsed_s"] for r in results) / done
    avg_tok = sum(r["completion_tokens"] for r in results) / done
    avg_tps = sum(r["tok_s"] for r in results) / done
    eta_hr = (total_target - done) * avg_s / 3600.0

    by_dom = defaultdict(lambda: [0, 0])
    for r in results:
        by_dom[r["domain"]][1] += 1
        if r["correct"]:
            by_dom[r["domain"]][0] += 1

    lines = [
        "# GPQA-Diamond Live Eval — Qwen4-35B-A3B Pi-Agent v3 Q4K-Mixed (Strata)",
        "",
        f"- **Parameters**: `effort={effort}`, `temp=1.0`, `top_p=0.95`, `top_k=20`, `min_p=0`, `presence_penalty=0`, `rep_penalty=1.0`, `max_tokens={max_tokens}`, `ctx=98304`, `seed={seed}`",
        f"- **Progress**: `{done} / {total_target}` ({done/total_target*100:.1f}%)",
        f"- **Accuracy**: **`{correct}/{done} ({acc:.2f}%)`** (Reference: ISTA-DASLab BF16 `xhigh` = `88.72%`, HF community = `86.9%`)",
        f"- **Speed & Length**: Avg **`{avg_tps:.1f} tok/s`** | Avg `{avg_tok:.0f}` tok/Q | Avg `{avg_s:.1f}s`/Q | ETA remaining: **`{eta_hr:.2f} h`**",
        f"- **Truncated (`length`)**: `{truncated}` | **Unparsed**: `{no_extract}`",
        "",
        "## Domain Breakdown",
        "",
        "| Domain | Correct / Total | Accuracy |",
        "|---|---:|---:|",
    ]
    for dom in sorted(by_dom.keys()):
        c, t = by_dom[dom]
        lines.append(f"| {dom} | {c} / {t} | {c/t*100:.1f}% |")

    lines += [
        "",
        "## Per-Question Log",
        "",
        "| # | Domain | Subdomain | Gold | Pred | Result | Tokens | Speed | Time | Finish |",
        "|---:|---|---|:---:|:---:|:---:|---:|---:|---:|---|",
    ]
    for r in sorted(results, key=lambda x: x["idx"]):
        mark = "OK" if r["correct"] else "WRONG"
        pred = r["pred"] or "-"
        lines.append(
            f"| {r['idx']+1} | {r['domain']} | {r['subdomain']} | {r['gold']} | {pred} | {mark} | {r['completion_tokens']} | {r['tok_s']:.1f} tok/s | {r['elapsed_s']:.1f}s | {r['finish_reason']} |"
        )

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate local Strata Qwen4-35B-A3B on GPQA-Diamond.")
    ap.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    ap.add_argument("--api-base", default=DEFAULT_API_BASE)
    ap.add_argument("--api-key", default=DEFAULT_API_KEY)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--effort", default="xhigh", choices=["none", "low", "high", "xhigh"])
    ap.add_argument("--max-tokens", type=int, default=65536)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--limit", type=int, default=198, help="Number of questions to evaluate (198 for full GPQA-Diamond).")
    ap.add_argument("--show-text", action="store_true", help="Stream full reasoning and answer text live to stdout.")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_DIR)
    args = ap.parse_args()

    csv_path = ensure_dataset(args.csv)
    questions = load_questions(csv_path, seed=args.seed)
    target_n = min(args.limit, len(questions))
    subset = questions[:target_n]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = args.out_dir / f"results_{args.effort}_seed{args.seed}.jsonl"
    report_path = args.out_dir / f"report_{args.effort}_seed{args.seed}.md"
    log_path = args.out_dir / f"live_{args.effort}_seed{args.seed}.log"

    def log_line(msg: str) -> None:
        print(msg, flush=True)
        with log_path.open("a", encoding="utf-8") as lf:
            lf.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")

    completed: dict[int, dict] = {}
    if jsonl_path.exists():
        with jsonl_path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                completed[rec["idx"]] = rec

    log_line("=" * 96)
    log_line(
        f"GPQA-Diamond Full Eval | Model={args.model} | Effort={args.effort} | MaxTokens={args.max_tokens} | "
        f"Sampling: temp=1.0 top_p=0.95 top_k=20 min_p=0 pp=0 rp=1.0"
    )
    log_line(f"Target={target_n}/{len(questions)} | Resumed={len(completed)} | Report={report_path}")
    log_line("=" * 96)

    with httpx.Client() as client:
        for q in subset:
            idx = q["idx"]
            if idx in completed:
                r = completed[idx]
                status = "OK" if r["correct"] else "WRONG"
                print(
                    f"[{idx+1:3d}/{target_n}] (cached) {q['domain']:<9} | Gold={r['gold']} Pred={r['pred'] or '-'} [{status:5s}] | {r['completion_tokens']:5d} tok | {r['tok_s']:4.1f} tok/s | {r['elapsed_s']:5.1f}s",
                    flush=True,
                )
                continue

            done_now = len([i for i in completed if i < target_n])
            corr_now = sum(1 for i, r in completed.items() if i < target_n and r["correct"])
            acc_str = f"{corr_now}/{done_now} ({corr_now/done_now*100:.1f}%)" if done_now else "0/0"
            preview = " ".join(q["question"].split())[:180]
            log_line(f"\n[{idx+1:3d}/{target_n}] {q['domain']} / {q['subdomain']} | Gold={q['gold']} | Running={acc_str}")
            print(f"    Q: {preview}...", flush=True)

            prompt = PROMPT_TEMPLATE.format(
                question=q["question"],
                A=q["options"]["A"],
                B=q["options"]["B"],
                C=q["options"]["C"],
                D=q["options"]["D"],
            )
            title_prefix = f"GPQA [{done_now}/{target_n} {acc_str}] Q{idx+1} {q['domain']}"
            set_console_title(title_prefix)

            out = None
            last_err = None
            for attempt in range(1, 4):
                try:
                    out = stream_completion(
                        client=client,
                        api_base=args.api_base,
                        api_key=args.api_key,
                        model=args.model,
                        prompt=prompt,
                        effort=args.effort,
                        max_tokens=args.max_tokens,
                        show_text=args.show_text,
                        title_prefix=title_prefix,
                    )
                    break
                except Exception as e:
                    last_err = e
                    log_line(f"    [WARN] Q{idx+1} attempt {attempt}/3 failed: {type(e).__name__}: {e}")
                    time.sleep(5 * attempt)

            if out is None:
                log_line(f"    [ERROR] Q{idx+1} failed after 3 attempts: {last_err}")
                continue

            pred = extract_answer(out["content"]) or extract_answer(out["reasoning"])
            is_correct = pred == q["gold"]
            rec = {
                "idx": idx,
                "record_id": q["record_id"],
                "domain": q["domain"],
                "subdomain": q["subdomain"],
                "gold": q["gold"],
                "pred": pred,
                "correct": is_correct,
                **out,
            }
            completed[idx] = rec
            with jsonl_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")

            done_list = [completed[i] for i in sorted(completed.keys()) if i < target_n]
            c_so_far = sum(1 for r in done_list if r["correct"])
            acc_so_far = c_so_far / len(done_list) * 100.0
            avg_s = sum(r["elapsed_s"] for r in done_list) / len(done_list)
            eta_hr = (target_n - len(done_list)) * avg_s / 3600.0
            status = "OK" if is_correct else "WRONG"
            log_line(
                f"  => Gold={q['gold']} Pred={pred or '-'} [{status:5s}] | Running={c_so_far}/{len(done_list)} ({acc_so_far:5.1f}%) | "
                f"{out['completion_tokens']} tok ({out['tok_s']:.1f} tok/s) | {out['elapsed_s']:.1f}s | finish={out['finish_reason']} | ETA={eta_hr:.2f}h"
            )
            write_report(report_path, done_list, target_n, args.effort, args.seed, args.max_tokens)

    done_list = [completed[i] for i in sorted(completed.keys()) if i < target_n]
    write_report(report_path, done_list, target_n, args.effort, args.seed, args.max_tokens)
    c_final = sum(1 for r in done_list if r["correct"])
    acc_final = (c_final / len(done_list) * 100.0) if done_list else 0.0
    set_console_title(f"GPQA-Diamond DONE: {c_final}/{len(done_list)} ({acc_final:.2f}%)")
    log_line("=" * 96)
    log_line(f"DONE: {c_final}/{len(done_list)} ({acc_final:.2f}%) | Report: {report_path}")
    log_line("=" * 96)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

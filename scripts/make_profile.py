#!/usr/bin/env python3
"""Create a portable Strata profile and optional q4lite drafter wrapper."""
import argparse
import json
import pathlib
import shlex
p = argparse.ArgumentParser()
p.add_argument("--engine", type=pathlib.Path, required=True)
p.add_argument("--model", type=pathlib.Path, required=True)
p.add_argument("--ple", type=pathlib.Path, required=True)
p.add_argument("--tokenizer", type=pathlib.Path, required=True)
p.add_argument("--mtp", type=pathlib.Path)
p.add_argument("--dflash2", type=pathlib.Path)
p.add_argument("--profile", type=pathlib.Path, default=pathlib.Path("qwen4-pi.json"))
p.add_argument("--context", type=int, default=1048576, choices=(8192, 32768, 131072, 1048576))
p.add_argument("--output", type=int)
p.add_argument("--parallel", type=int, default=1, choices=(1, 2))
args = p.parse_args()
context = args.context
output = args.output if args.output is not None else min(262144, context - 8)
if not 0 < output <= min(262144, context - 8):
    p.error("output must be positive and no larger than min(262144, context - 8)")
for attr in ("engine", "model", "ple", "tokenizer", "mtp", "dflash2"):
    path = getattr(args, attr)
    if path is None:
        continue
    if not path.exists():
        p.error(f"{attr} path does not exist")
    setattr(args, attr, path.resolve(strict=True))
profile = args.profile.resolve()
extra = []
if args.dflash2:
    extra += ["--dflash2", str(args.dflash2)]
if args.mtp:
    extra += ["--mtp", str(args.mtp), "--spec", "2"]
if args.dflash2 and args.mtp:
    p.error("select a single verified drafter for the release profile")
command = args.engine
if extra:
    command = profile.with_suffix(".engine.sh")
    engine = shlex.quote(str(args.engine))
    flags = shlex.join(extra)
    with command.open("x") as f:
        f.write('#!/bin/sh\nfor a in "$@"; do\n  if [ "$a" = --serve ]; then\n'
                f'    exec {engine} "$@" {flags}\n  fi\ndone\nexec {engine} "$@"\n')
    command.chmod(0o700)
data = {
    "exe": str(command), "cwd": str(profile.parent), "tokenizer": str(args.tokenizer),
    "model_name": "qwen4-35b-a3b-ultra", "arch": "qwen4exp_q4_lite",
    "args": ["--model", str(args.model), "--ple-gguf", str(args.ple), "--max-ctx", str(context), "--kv", "int8", "--parallel", str(args.parallel)],
    "host": "127.0.0.1", "port": 8081, "open_browser": False,
    "drafting": "off", "effort": "off", "thinking": False, "backend": "hip", "engine_ready_s": 748,
    "env": dict(STRATA_Q4_GRAPH="1", STRATA_Q4_PF_I8="1", STRATA_Q4_PF_GDN_TC="1", STRATA_Q4_SUFFIX_DRAFT="1"),
}
with profile.open("x") as f:
    json.dump(data, f, indent=2)
    f.write("\n")
with profile.with_suffix(".shared-settings.json").open("x") as f:
    json.dump({"max_tokens": output}, f)
    f.write("\n")
print(f"strata serve --profile {shlex.quote(str(profile))} --offline --host 127.0.0.1 --port 8081 --parallel {args.parallel}")

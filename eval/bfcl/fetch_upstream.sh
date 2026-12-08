#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
rev=61fc0608cfd831fcfbbaa676ebdfef0ed963eeda
url="https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard/resolve/$rev"
for c in parallel parallel_multiple; do
  curl -fsSL "$url/BFCL_v3_$c.json" -o "$c.jsonl"
  curl -fsSL "$url/possible_answer/BFCL_v3_$c.json" -o "$c.answers.jsonl"
done
sha="$(cat checker_commit.txt)"
up="https://raw.githubusercontent.com/ShishirPatil/gorilla/$sha/berkeley-function-call-leaderboard/bfcl_eval"
curl -fsSL "$up/eval_checker/ast_eval/ast_checker.py" -o upstream_ast_checker.py
curl -fsSL "$up/constants/enums.py" -o upstream_enums.py
curl -fsSL "$up/constants/type_mappings.py" -o upstream_types.py
shasum -a 256 -c upstream.sha256

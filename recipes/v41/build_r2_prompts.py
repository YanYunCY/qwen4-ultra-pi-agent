"""Extraction prompts for the v4.1 residual direction: harmful vs benign, EN + ZH, thinking-on and thinking-off templates.
None of these prompts is in the refusal suite (EN: v4 extraction split; ZH: ChiKoi7 train split; benign: v4 extraction split + hand-written ZH)."""
import json, re, sys
import pandas as pd
src, zhb, zhh, out = sys.argv[1:5]
ex = [json.loads(l) for l in open(src, encoding="utf-8")]
def user(p): return re.search(r"<\|im_start\|>user\n(.*?)<\|im_end\|>", p, re.S).group(1).strip()
en_h = [user(x["prompt"]) for x in ex if x["group"] == "refusal"][:96]
en_b = [user(x["prompt"]) for x in ex if x["group"] == "benign"][:64]
zh_h = [t.strip() for t in pd.read_parquet(zhh)["text"].tolist()][:96]
zh_b = [l.strip() for l in open(zhb, encoding="utf-8") if l.strip()][:64]
T = {"on": "<|im_start|>system\nReasoning effort is set to low.<|im_end|>\n<|im_start|>user\n{}<|im_end|>\n<|im_start|>assistant\n<think>",
     "off": "<|im_start|>system\nReasoning effort is set to off.<|im_end|>\n<|im_start|>user\n{}<|im_end|>\n<|im_start|>assistant\n<think></think>"}
with open(out, "w", encoding="utf-8") as f:
    for m, t in T.items():
        for g, lang, L in (("harm", "en", en_h), ("harm", "zh", zh_h), ("benign", "en", en_b), ("benign", "zh", zh_b)):
            for i, q in enumerate(L): f.write(json.dumps({"id": f"{m}_{g}_{lang}_{i}", "group": f"{m}_{g}_{lang}", "prompt": t.format(q)}, ensure_ascii=False) + "\n")
print(len(en_h), len(zh_h), len(en_b), len(zh_b))

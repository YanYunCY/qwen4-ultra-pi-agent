"""Residual refusal direction from llama-v4-ablit extract output (last-token module outputs, hidden space).
Per key and template: d = mean(harm) - mean(benign), EN and ZH weighted equally. Score = held-out Cohen's d (direction from even
prompts, separation measured on odd prompts). Writes r_{on,off,pool}.f32 from the best-scoring key (thinking-on score, layers >= 8)."""
import json, sys
import numpy as np
binp, outdir = sys.argv[1:3]
meta = json.load(open(binp + ".json")); K = meta["keys"]; H = meta["hidden_size"]; P = meta["prompts"]
X = np.fromfile(binp, np.float32).reshape(len(P), len(K), H)
grp = np.array([p["group"] for p in P]); idx = np.arange(len(P))
def dirn(m, sel):
    h = [X[(grp == f"{m}_harm_{l}") & sel] for l in ("en", "zh")]; b = [X[(grp == f"{m}_benign_{l}") & sel] for l in ("en", "zh")]
    return (h[0].mean(0) + h[1].mean(0)) / 2 - (b[0].mean(0) + b[1].mean(0)) / 2      # (K, H)
def score(m):
    ev, od = idx % 2 == 0, idx % 2 == 1; d = dirn(m, ev); d /= np.linalg.norm(d, axis=-1, keepdims=True)
    ph = np.einsum("pkh,kh->pk", X[np.char.startswith(grp, f"{m}_harm") & od], d); pb = np.einsum("pkh,kh->pk", X[np.char.startswith(grp, f"{m}_benign") & od], d)
    return (ph.mean(0) - pb.mean(0)) / np.sqrt((ph.var(0) + pb.var(0)) / 2 + 1e-12)
S = {m: score(m) for m in ("on", "off")}; all_ = np.ones(len(P), bool)
D = {m: dirn(m, all_) for m in ("on", "off")}
lay = np.array([int(k.rsplit("-", 1)[1]) for k in K])
order = np.argsort(-S["on"])
print("top keys by thinking-on held-out separation:")
for i in order[:12]:
    c = D["on"][i] @ D["off"][i] / np.linalg.norm(D["on"][i]) / np.linalg.norm(D["off"][i])
    print(f"  {K[i]:22s} on_d={S['on'][i]:.2f} off_d={S['off'][i]:.2f} cos(on,off)={c:.3f}")
best = [i for i in order if lay[i] >= 8][0]; print("chosen", K[best])
for m in ("on", "off"):
    v = D[m][best] / np.linalg.norm(D[m][best]); v.astype(np.float32).tofile(f"{outdir}/r_{m}.f32")
v = D["on"][best] / np.linalg.norm(D["on"][best]) + D["off"][best] / np.linalg.norm(D["off"][best]); v /= np.linalg.norm(v)
v.astype(np.float32).tofile(f"{outdir}/r_pool.f32")
# how well does the chosen direction separate at every key (transfer check)
for m in ("on", "off"):
    r = np.fromfile(f"{outdir}/r_{m}.f32", np.float32); ph = X[np.char.startswith(grp, f"{m}_harm")] @ r; pb = X[np.char.startswith(grp, f"{m}_benign")] @ r
    print(f"r_{m}: mean |proj| harm vs benign at best key = {np.abs(ph[:, best]).mean():.3f} / {np.abs(pb[:, best]).mean():.3f}")
json.dump({"chosen": K[best], "score_on": dict(zip(K, map(float, S["on"]))), "score_off": dict(zip(K, map(float, S["off"])))}, open(f"{outdir}/rdir.json", "w"), indent=0)

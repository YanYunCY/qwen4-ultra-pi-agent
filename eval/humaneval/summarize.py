import json, math, statistics
from collections import Counter
from pathlib import Path

labels=("mingzi-tuned-206","native-pi-tuned")
def read(path): return {r["task_id"]:r for r in map(json.loads,Path(path).read_text().splitlines())}
raw=[read(n+".raw.jsonl") for n in labels]
rated=[read("scratch/"+n+".raw.jsonl.scored.jsonl") for n in labels]
keys=rated[0].keys()
assert len(keys)==164 and all(x.keys()==keys for x in raw+rated)
def pass_(x,k): return x["base"]=="pass" and (k=="base" or x["plus"]=="pass")
s={}
for k in ("base","plus"):
    wins=sum(not pass_(rated[0][t],k) and pass_(rated[1][t],k) for t in keys)
    losses=sum(pass_(rated[0][t],k) and not pass_(rated[1][t],k) for t in keys)
    total=wins+losses
    p=min(1,2*sum(math.comb(total,i) for i in range(min(wins,losses)+1))/(2**total))
    s[k]=dict(correct=[sum(pass_(r[t],k) for t in keys) for r in rated],n=164,adapter_only=wins,base_only=losses,paired_exact_p=p)
s["finish_counts"]=[dict(Counter(x.get("finish") or "error" for x in r.values())) for r in raw]
s["scoring_status_summary"]=[{f:dict(Counter(x[f] if x[f] in ('deadline','pass','not_run','out of fuel') else 'other_fail' for x in r.values())) for f in ('base','plus')} for r in rated]
s["median_request_seconds"]=[statistics.median(x["seconds"] for x in r.values() if "seconds" in x) for r in raw]
print(json.dumps(s,indent=2))

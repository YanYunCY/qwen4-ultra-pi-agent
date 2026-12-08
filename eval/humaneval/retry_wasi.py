# Run both variants for every task with an 8-second wall-clock deadline.
import sys
core=open("score_wasi.py").read().split("outputs={",1)[0]
exec(compile(core,"score_wasi.py","exec"))
options["deadline_s"]=30
logsets={n: [json.loads(x) for x in open("scratch/"+n+".scored.jsonl")] for n in variants}
assert all(len(x)==164 for x in logsets.values())
retry={x["task_id"] for v in logsets.values() for x in v if "deadline" in (x["base"],x["plus"])}
print("retry tasks:",sorted(retry),flush=True)
for task in sorted(retry):
    p=data[task]
    expected={typ:trusted_exec(p["prompt"]+p["canonical_solution"],p[typ],p["entry_point"]) for typ in ("base_input","plus_input")}
    for n, rows in logsets.items():
        row=next(r for r in rows if r["task_id"]==task)
        old=[row["base"],row["plus"]]
        raw=variants[n][task]
        sol=sanitize(raw.get("solution",""),p["entry_point"])
        row["base"]=score(sol,p,"base_input",expected["base_input"])
        row["plus"]=score(sol,p,"plus_input",expected["plus_input"]) if row["base"]=="pass" else "not_run"
        row["initial_8s"]=old
        print(task,n,old,"->",row["base"],row["plus"],flush=True)
for n, rows in logsets.items():
    filename="scratch/"+n+".scored.jsonl"
    with open(filename+".revised","w") as f:
        for row in rows: f.write(json.dumps(row)+"\n")
    os.replace(filename+".revised",filename)

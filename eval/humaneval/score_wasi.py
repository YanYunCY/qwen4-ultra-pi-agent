import gzip, json, os, pickle, sys, time
from collections import Counter
from evalplus.sanitize import sanitize
from evalplus.gen.util import trusted_exec
from wasi_python import run

guest = r"""
import contextlib, io, math, pickle, sys
candidate, entry, inputs, expected, atol = pickle.loads(sys.stdin.buffer.read())
class Sink(io.TextIOBase):
    def write(self, s): return len(s)
dst=Sink()
with contextlib.redirect_stdout(dst), contextlib.redirect_stderr(dst):
    ns={}
    exec(candidate,ns)
    f=ns[entry]
    for args, exp in zip(inputs,expected):
        out=f(*args)
        if entry=="find_zero":
            assert abs(sum(coef*math.pow(out,i) for i,coef in enumerate(args[0]))) <= atol
            continue
        exact=out==exp
        if atol==0 and (isinstance(exp,float) or isinstance(exp,(list,tuple)) and exp and all(isinstance(i,float) for i in exp)):
            atol=1e-6
        if not exact and atol:
            assert type(out)==type(exp)
            if isinstance(exp,(list,tuple)): assert len(out)==len(exp)
            import numpy as np
            assert np.allclose(out,exp,rtol=1e-7,atol=atol)
        else:
            assert exact
print("EVAL_PASS")
"""
options=dict(root=False, grants=(),deadline_s=8,memory_bytes=512*1024*1024,output_bytes=4096,cache_dir=None)
probe=run(["-c", """import socket
try: open('/etc/passwd')
except OSError: print('file_denied')
else: raise RuntimeError('file access')
try: socket.socket()
except OSError: print('socket_denied')
else: raise RuntimeError('socket access')
"""], env={}, **options)
assert probe.exit_code==0 and probe.stdout==b'file_denied\nsocket_denied\n', (probe.stdout,probe.stderr,probe.trapped)
data={r['task_id']:r for r in map(json.loads,gzip.open("dataset.gz"))}
variants={}
for filename in sys.argv[1:]:
    rows=list(map(json.loads,open(filename)))
    assert len(rows)==164 and {r['task_id'] for r in rows}==set(data)
    variants[filename]={r['task_id']:r for r in rows}
def score(code,p,key,exp):
    result=run(["-c",guest],stdin=pickle.dumps((code,p["entry_point"],p[key],exp,p["atol"]),protocol=4),env={},**options)
    if result.exit_code==0 and result.stdout==b'EVAL_PASS\n': return "pass"
    if result.trapped: return str(result.trapped)
    if result.stderr:
        return result.stderr.decode(errors="replace").splitlines()[-1][:180]
    return f"exit={result.exit_code}"
outputs={n:open("scratch/"+n+".scored.jsonl","w",buffering=1) for n in variants}
for i, (k,p) in enumerate(data.items()):
    expected={typ:trusted_exec(p["prompt"]+p["canonical_solution"],p[typ],p["entry_point"]) for typ in ("base_input","plus_input")}
    for name, by_id in variants.items():
        raw=by_id[k]
        sol=sanitize(raw.get("solution",""),p["entry_point"])
        assert isinstance(sol,str)
        b=score(sol,p,"base_input",expected["base_input"])
        a=score(sol,p,"plus_input",expected["plus_input"]) if b=="pass" else "not_run"
        outputs[name].write(json.dumps(dict(task_id=k,base=b,plus=a,finish=raw.get("finish"),request_error=raw.get("error"))) + "\n")
    if i%10==0: print(f"rated {i+1}/164",flush=True)

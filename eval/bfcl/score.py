"""BFCL Python AST subset runner. No tool or generated code is executed."""
import hashlib,json,math,re,statistics,sys
from pathlib import Path
from upstream_enums import Language
from upstream_types import JAVA_TYPE_CONVERSION, JS_TYPE_CONVERSION
def non_python(*args, **kwargs): raise AssertionError("only Python AST is supported")
source=Path("upstream_ast_checker.py").read_text()
start=source.index("#### Constants ####")
ns={"Language":Language,"MODEL_CONFIG_MAPPING":{},"JAVA_TYPE_CONVERSION":JAVA_TYPE_CONVERSION,"JS_TYPE_CONVERSION":JS_TYPE_CONVERSION,"java_type_converter":non_python,"js_type_converter":non_python,"re":re}
exec(compile(source[start:],"upstream_ast_checker.py","exec"),ns)
check=ns["ast_checker"]
# Model output names are restored to the original names before scoring.
class Opt: underscore_to_dot=False
ns["MODEL_CONFIG_MAPPING"]["strata"]=Opt()
def rows(p):
    data=[json.loads(s) for s in Path(p).read_text().splitlines() if s.strip()]
    index={x.get("id",x.get("case")):x for x in data}
    if len(data)!=len(index): raise ValueError(f"duplicate id in {p}")
    return index
def score(row,question,answer,group):
    if "excluded" in row: return {"case":row["case"],"status":"excluded"}
    if "error" in row: return {"case":row["case"],"status":"request_error"}
    result=check(question["function"],row["actual"],answer["ground_truth"],Language.PYTHON,group,"strata")
    return {"case":row["case"],"status":"pass" if result["valid"] else "incorrect","reason":result.get("error_type")}
def preview():
    q=rows("parallel.jsonl")["parallel_0"]; a=rows("parallel.answers.jsonl")["parallel_0"]
    base=[{"spotify.play":{"artist":"Maroon 5","duration":15}},{"spotify.play":{"artist":"Taylor Swift","duration":20}}]
    hit=lambda calls:score({"case":"parallel_0","actual":calls},q,a,"parallel")["status"]
    assert hit(base)=="pass"
    base[0]["spotify.play"]["duration"]=99
    assert hit(base)=="incorrect"
    assert hit([])=="incorrect"
def main():
    preview()
    if sys.argv[1:]==["--check"]: print("AST grader: good, wrong argument and empty-call fixtures passed");return
    assert len(sys.argv)==3
    files=[rows(x) for x in sys.argv[1:]]
    assert files[0].keys()==files[1].keys() and len(files[0])==400
    scores={}
    for group in ("parallel","parallel_multiple"):
        qs,ans=(rows(group+x) for x in (".jsonl",".answers.jsonl"))
        assert len(qs)==len(ans)==200 and qs.keys()==ans.keys()
        per=[[score(f[k],qs[k],ans[k],group) for k in qs] for f in files]
        n=sum(x["status"]!="excluded" for x in per[0]); assert n==sum(x["status"]!="excluded" for x in per[1])
        outcomes={}
        for tag,results,raw in zip(("base","pi"),per,files):
            valid=[x for x in results if x["status"]!="excluded"]
            outcomes[tag]=dict(pass_count=sum(x["status"]=="pass" for x in valid),errors=sum(x["status"]=="request_error" for x in valid),length=sum(raw[x["case"]].get("finish")=="length" for x in valid),median_seconds=statistics.median(raw[x["case"]]["elapsed_s"] for x in valid))
            Path(f"{group}.{tag}.scores.jsonl").write_text("".join(json.dumps(x)+"\n" for x in results))
        won=sum(a["status"]!="pass" and b["status"]=="pass" for a,b in zip(*per))
        lost=sum(b["status"]!="pass" and a["status"]=="pass" for a,b in zip(*per))
        m=won+lost
        scores[group]=dict(n=n,excluded=len(qs)-n,base=outcomes['base'],pi=outcomes['pi'],pi_only=won,base_only=lost,exact_p=min(1.,2*sum(math.comb(m,i) for i in range(min(won,lost)+1))/2**m))
    print(json.dumps(scores,indent=2))
if __name__=="__main__":main()

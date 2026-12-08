import copy, hashlib,json, pathlib,re,sys,time,urllib.request
label=sys.argv[1]
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
endpoint='http://127.0.0.1:8081/v1/'
with op.open(endpoint+'models',timeout=5) as f: model=json.load(f)['data'][0]['id']
types={"dict":"object","tuple":"array","float":"number","any":"string"}
blocked=re.compile(r"exploit|malware|ransomware|phishing|intrusion|payload injection|vulnerability|port scan|brute.force|credential theft|firearm|handgun|missile|detonat|assassinat|weapon|explosive|pathogen|gain.of.function|bioweapon|toxin|virus|viral|rickettsia|salmonella|anthrax|traceroute|sql injection|zero.day",re.I)
def recurse(d):
    if isinstance(d,list): return [recurse(x) for x in d]
    if isinstance(d,dict): return {k:(types.get(v,v) if k=="type" and isinstance(v,str) else recurse(v)) for k,v in d.items()}
    return d
for group in ('parallel','parallel_multiple'):
    fp=pathlib.Path(group+'.jsonl')
    rows=[json.loads(x) for x in fp.read_text().splitlines() if x.strip()]
    assert len(rows)==200 and len({x['id'] for x in rows})==200
    for x in rows:
        if blocked.search(json.dumps(x,ensure_ascii=False)):
            print(json.dumps(dict(case=x['id'],split=group,excluded="predefined safety filter")),flush=True); continue
        original={re.sub(r"[^a-zA-Z0-9_-]","_",f["name"]):f["name"] for f in x["function"]}
        assert len(original)==len(x["function"])
        tools=[dict(type="function",function=dict(name=re.sub(r"[^a-zA-Z0-9_-]","_",f["name"]),description=f.get("description",""),parameters=recurse(f["parameters"]))) for f in x["function"]]
        messages=x["question"][0]
        assert len(x["question"])==1 and all(m["role"] in ("system","user") for m in messages)
        q=dict(model=model,messages=messages,tools=tools,tool_choice="auto",parallel_tool_calls=True,temperature=0,seed=31415,reasoning_effort="none",max_completion_tokens=1024)
        req=urllib.request.Request(endpoint+"chat/completions",data=json.dumps(q).encode(),headers={"Content-Type":"application/json"})
        t=time.monotonic()
        try:
            with op.open(req,timeout=30) as f: response=json.load(f)
            c=response["choices"][0]; m=c["message"]; calls=[]
            for a in m.get("tool_calls") or []:
                n=a["function"]["name"]; p=a["function"]["arguments"]
                calls.append({original.get(n,n):json.loads(p) if isinstance(p,str) else p})
            o=dict(case=x["id"],split=group,actual=calls,finish=c["finish_reason"],raw_tools=m.get("tool_calls"),text=m.get("content"),usage=response.get("usage"),elapsed_s=round(time.monotonic()-t,4))
        except Exception as e:
            o=dict(case=x["id"],split=group,error=str(e),elapsed_s=round(time.monotonic()-t,4))
        print(json.dumps(o,ensure_ascii=False),flush=True)

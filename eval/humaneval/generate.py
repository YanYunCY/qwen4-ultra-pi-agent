import gzip,json,sys,urllib.request,time
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
base='http://127.0.0.1:8081/v1/'
with op.open(base+'models',timeout=5) as f: model=json.load(f)['data'][0]['id']
rows=[json.loads(x) for x in gzip.open('HumanEvalPlus.jsonl.gz','rt')]
assert len(rows)==164 and len(set(r['task_id'] for r in rows))==164
for r in rows:
 p='Implement the Python function below. Return one complete Python code block including any imports and the function. No explanation or tests.\n\n'+r['prompt']
 q=dict(model=model,messages=[dict(role='user',content=p)],temperature=0,seed=31415,max_completion_tokens=1536,reasoning_effort='none',stream=False)
 start=time.monotonic()
 try:
  req=urllib.request.Request(base+'chat/completions',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
  with op.open(req,timeout=30) as f: x=json.load(f)
  c=x['choices'][0]; content=c['message']['content']
  assert isinstance(content,str) and content.strip()
  out=dict(task_id=r['task_id'],solution=content,finish=c['finish_reason'],usage=x.get('usage'),seconds=round(time.monotonic()-start,3))
 except Exception as e:
  out=dict(task_id=r['task_id'],error=str(e))
 print(json.dumps(out,ensure_ascii=False),flush=True)

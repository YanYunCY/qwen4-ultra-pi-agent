import json,time,urllib.request,urllib.error,sys
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
base='http://127.0.0.1:8081'
mode=sys.argv[1]
n={'quick':4800,'full':62400}.get(mode,0)
print('test',mode,flush=True)
if mode=='caps':
 for mode,limit in [('none',131072),('high',262144)]:
  q=dict(model='qwen4-35b-a3b-ultra',messages=[dict(role='user',content='What is 6 times 7? Answer in one short line.')],reasoning_effort=mode,max_completion_tokens=limit,temperature=0)
  t=time.monotonic()
  try:
   with op.open(urllib.request.Request(base+'/v1/chat/completions',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'}),timeout=70) as res: z=json.load(res)
   c=z['choices'][0];print('REQUEST_LIMIT',limit,'HTTP 200','finish',c['finish_reason'],'answer',(c['message'].get('content') or '')[:50],'usage',z.get('usage'),'sec',round(time.monotonic()-t,2),flush=True)
  except urllib.error.HTTPError as e: print('REQUEST_LIMIT',limit,'HTTP',e.code,e.read(600).decode(),flush=True)
 sys.exit(0)
lines=[f'{i:06d} INFO nightly job completed normally; no changes.' for i in range(n)]
for i,k in [(1,'ALPHA-7319'),(n//2,'BRAVO-4826'),(n-2,'DELTA-6492')]:lines[i]=f'CHECKPOINT secret code is {k}.'
s='Read this synthetic log. Report only the three CHECKPOINT codes in occurrence order.\n'+'\n'.join(lines)+'\nWhat are the three CHECKPOINT codes?'
q=dict(model='qwen4-35b-a3b-ultra',messages=[dict(role='user',content=s)],reasoning_effort='none',max_tokens=80,temperature=0)
t=time.monotonic()
with op.open(urllib.request.Request(base+'/v1/chat/completions',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'}),timeout=2400) as res: z=json.load(res)
answer=z['choices'][0]['message']['content'] or ''; toks=z.get('usage',{}).get('prompt_tokens',0)
print('TOKENS',toks,'TIME',round(time.monotonic()-t,2),'ANSWER',answer[:400],flush=True)
expected=['ALPHA-7319','BRAVO-4826','DELTA-6492']; inds=[answer.find(x) for x in expected]
assert min(inds)>=0 and inds==sorted(inds) and toks>(32768 if mode=='quick' else 925000),(inds,toks)
print('VERIFIED',mode,flush=True)

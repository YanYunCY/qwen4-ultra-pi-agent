import json, sys, urllib.request, time, hashlib
op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
base='http://127.0.0.1:8081'
with op.open(base+'/v1/models',timeout=5) as f: model=json.load(f)['data'][0]['id']
code='\n'.join(f'def handler_{i}(value):\n    result = value.strip().lower()\n    return result if result else "empty"\n' for i in range(12))
questions=[
 ('edit', 'Return only the entire following Python code with handler_6 renamed normalize_entry, preserving all other text.\n'+code),
 ('fresh', 'Write a complete Python 3.11 implementation of a generic binary min-heap from scratch with push, pop, peek, and ten unittest cases. No heapq. Put only code in your answer.'),
 ('chinese','用中文解释并给出一个纯 Python 的生产者与消费者队列实现，支持背压、超时、优雅关闭和线程安全。给出简短测试和边界处理。'),
]
for n in (8,12,16):
 c='\n'.join(f'def parse_record_{i}(value):\n    clean = value.strip().lower()\n    return clean if clean else "empty"\n' for i in range(n))
 questions.append((f'refactor-{n}',f'Return only the entire Python module, preserving it exactly except rename parse_record_0 to normalize_record. No markdown.\n{c}'))
for name,prompt in questions:
 q=dict(model=model,messages=[dict(role='user',content=prompt)],temperature=0,seed=31415,max_completion_tokens=512,reasoning_effort='none',stream=True,stream_options=dict(include_usage=True))
 req=urllib.request.Request(base+'/v1/chat/completions',data=json.dumps(q).encode(),headers={'Content-Type':'application/json'})
 start=time.monotonic(); first=last=None; usage={}; parts=[]; finish=None
 try:
  with op.open(req,timeout=85) as r:
   for line in r:
    if not line.startswith(b'data: ') or b'[DONE]' in line: continue
    x=json.loads(line[6:]); usage=x.get('usage') or usage
    if x.get('error'): raise RuntimeError(x['error'])
    for c in x.get('choices',[]):
     y=c.get('delta',{}).get('content')
     if y:
      last=time.monotonic()
      if first is None: first=last
      parts.append(y)
     finish=c.get('finish_reason') or finish
  n=usage.get('completion_tokens'); data=''.join(parts)
  assert first is not None and n and data
  print(json.dumps(dict(label=sys.argv[1],task=name,tokens=n,ttft=round(first-start,3),seconds=round(time.monotonic()-start,3),tok_s=round((n-1)/max(last-first,0.01),2),finish=finish,hash=hashlib.sha256(data.encode()).hexdigest(),correct_edit=(data.strip()==code.replace('handler_6','normalize_entry').strip()) if name=='edit' else ((data.strip()==prompt.split('No markdown.\n',1)[1].replace('parse_record_0','normalize_record').strip()) if name.startswith('refactor') else None)),ensure_ascii=False),flush=True)
 except Exception as err:
  print(json.dumps(dict(label=sys.argv[1],task=name,error=str(err))),flush=True)

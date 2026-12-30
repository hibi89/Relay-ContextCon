import time,json,requests,base64,argparse,statistics
from pathlib import Path
from cases import cases,tickets
from setup_run import start
from bridge import call

def choose(t,docs):
    prompt=f"Ticket {t['code']} Atlas {t['version']}: {t['body']}\nPick the exact matching article from the retrieved handbook. Return only its three-character code, or NONE.\n{docs}"
    r=requests.post('http://127.0.0.1:11434/api/generate',json=dict(model='qwen3:4b-instruct',prompt=prompt,stream=False,options=dict(temperature=0,num_predict=12,num_ctx=2048)),timeout=120)
    r.raise_for_status()
    x=r.json()
    return x['response'].strip(),x['prompt_eval_count'],x['eval_count']

def resolve(t,p,ledger,review):
    begin=time.perf_counter()
    a=dict(datapack_id=p,conversation_id=call('conversation_create',datapack_id=p,title=f"{t['agent']} / {t['id']}")['id'])
    def op(method,**kw):
        out=call(method,**a,**kw)
        if 'error' in out:raise RuntimeError(out)
        return out
    q=t['code']+' '+t['title']+' '+t['body']
    res=op('context_search',query=q,limit=24)['results']
    scope='Atlas '+t['version']+' | '+t['code']+' | '
    for chunk in res['knowledge_base']:
        meta=chunk.get('metadata_filters') or {}
        if meta.get('source')=='memory':
            res['memory'].append(dict(id=meta['memory_id'],memory=chunk['chunk_text']))
    seen=[m for m in res['memory'] if m['id'] in ledger and ledger[m['id']]['text']==m['memory'] and ledger[m['id']]['code']==t['code']]
    match=next((m for m in seen if m['memory'].startswith(scope)),None)
    steps=['Search Meko','Check version']
    src=None;mid=None;fix=None;pin=pout=0
    if match:
        mid=match['id'];src=ledger[mid]['ticket']
        fix=match['memory'].split(' | ')[-1];status='Reuse'
        steps.append('Reuse fix')
    elif seen:
        src=ledger[seen[0]['id']]['ticket'];mid=seen[0]['id']
        status='Hold';steps.append('Escalate')
    else:
        docs=op('knowledgebase_search',query=q)['results']
        text='\n'.join(d['chunk_text'] for d in docs)
        code,pin,pout=choose(t,text)
        line=next((x for x in text.splitlines() if x.startswith(scope) and code==t['code']),None)
        steps+=['Read handbook','Ask Qwen','Review']
        status='Hold'
        if line and review(line):
            fix=line.split(' | ')[-1]
            mid=op('memory_add',text=line,metadata={'ticket':str(t['id']),'agent':t['agent']})['results'][0]['id']
            proof=op('memory_promote',memory_ids=[mid])
            if mid not in proof['inserted_ids']+proof['updated_ids']:raise ValueError(proof)
            ledger[mid]=dict(text=line,code=code,ticket=t['id'])
            status='Learn';steps+=['Save fix','Promote']
    steps.append('Record outcome')
    op('conversation_add_message',input=q+' / '+t['version'],output=fix or 'Review required. No fix issued.')
    return dict(**t,conversation=a['conversation_id'],fix=fix,status=status,source=src,memory=mid,steps=steps,prompt=pin,completion=pout,ms=round(1000*(time.perf_counter()-begin),1))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--review',action='store_true')
    ap.add_argument('--out',default='run.json')
    args=ap.parse_args()
    p=start();ledger={};rows=[]
    def review(line):
        if args.review:return input(line+'\nApprove this fix? [y/N] ').lower()=='y'
        return line in [f'Atlas 3.2 | {c} | {title} | {fix}' for c,title,_,fix in cases]
    for t in tickets():
        r=resolve(t,p,ledger,review)
        print(t['id'],r['status'],r['ms'],r['prompt']+r['completion'],flush=True)
        rows.append(r)
        Path(args.out).write_text(json.dumps(dict(pack=p,review='manual' if args.review else 'fixture',rows=rows),indent=2),encoding='utf8')
    c=rows[-1]['conversation']
    print(str(call('artifact_put',conversation_id=c,datapack_id=p,filename='relay.json',content_type='application/json',content_base64=base64.b64encode(Path(args.out).read_bytes()).decode()))[:180])
    for label in ['Learn','Reuse','Hold']:
        group=[r for r in rows if r['status']==label]
        if group:print(label,len(group),statistics.median(r['ms'] for r in group),sum(r['prompt']+r['completion'] for r in group))
if __name__=='__main__':main()


import json,sys,statistics
from cases import tickets,cases
from pathlib import Path
rows=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else 'docs/final.json').read_text(encoding='utf8'))['rows']
assert len(rows)==len({r['conversation'] for r in rows})==36
for i,(t,r) in enumerate(zip(tickets(),rows)):
    assert all(r[k]==v for k,v in t.items())
    assert r['status']==('Learn' if i<6 else 'Reuse' if i<30 else 'Hold')
    assert r['fix']==(cases[i%6][-1] if i<30 else None)
    if i>=6:
        original=rows[i%6]
        assert r['source']==original['id'] and r['memory']==original['memory']
        assert r['prompt']==r['completion']==0
        assert (r['version']==original['version'])==(i<30)
for g in [rows[:6],rows[6:30],rows[30:]]:
    print(g[0]['status'],len(g),statistics.median(r['ms'] for r in g),'ms',sum(r['prompt']+r['completion'] for r in g),'generation tokens')


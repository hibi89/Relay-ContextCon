import json,requests,os,subprocess
def connect():
    if os.getenv('MEKO_TOKEN'): return os.environ['MEKO_TOKEN']
    return subprocess.check_output(['wsl','-d','Ubuntu','--exec','bash','-lc','~/relay-meko/bin/meko token --data-dir ~/relay-meko/store'],text=True).strip()
token=connect()
def rpc(method,params):
    r=requests.post('http://127.0.0.1:17877/mcp',headers={'Authorization':'Bearer '+token,'Accept':'application/json, text/event-stream'},json=dict(jsonrpc='2.0',id=1,method=method,params=params),timeout=30)
    if r.status_code!=200: raise RuntimeError((r.status_code,r.text[:130]))
    x=r.json()
    if 'error' in x: raise RuntimeError(x['error'])
    return x['result']
def call(name,/,**arguments):
    x=rpc('tools/call',dict(name=name,arguments=arguments))
    s=x['content'][0]['text']
    if x.get('isError'):raise ValueError(s[:300])
    try:return json.loads(s)
    except ValueError:return s
if __name__=='__main__':
    tools=rpc('tools/list',{})['tools']
    for t in tools:print(t['name'],','.join(t['inputSchema']['properties']))




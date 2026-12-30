from bridge import *
from cases import *
import pathlib,time,tempfile
def start():
    c=call('conversation_create',title='Relay onboarding')['id']
    p=call('datapack_create',name='Relay '+c[:8],conversation_id=c)['datapack_id']
    a=dict(datapack_id=p,conversation_id=call('conversation_create',datapack_id=p,title='Policy')['id'])
    with tempfile.TemporaryDirectory() as d:
        path=pathlib.Path(d)/'Atlas.md'
        path.write_text(handbook(),encoding='utf8')
        loc=subprocess.check_output(['wsl','-d','Ubuntu','--exec','wslpath','-a',path.as_posix()],text=True).strip() if os.name=='nt' else str(path)
        call('knowledgebase_upload_file',**a,path=loc)
        for _ in range(20):
            kb=call('knowledgebase_search',**a,query='P17 PDF')
            if 'P17' in str(kb): break
            time.sleep(1)
        else:raise ValueError(str(kb)[:300])
        print('Handbook indexed')
    return p
if __name__=='__main__': print(start())


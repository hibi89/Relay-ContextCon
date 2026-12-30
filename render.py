from pathlib import Path
import sys,json
def build(path):
    data=json.loads(path.read_text(encoding='utf8'))
    rows=data['rows']
    if len(rows)!=36: raise ValueError('Incomplete run')
    html=Path('board.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(data).replace('<','\\u003c'))
    target=path.with_suffix('.html')
    target.write_text(html,encoding='utf8')
    return target
if __name__=='__main__':build(Path(sys.argv[1]))

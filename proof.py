"""Generate two genuine PDF test fixtures and render a browser comparison."""
import base64,json,sys,pymupdf as pdf
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
def sample(folder,vector):
    path=folder/('vector.pdf' if vector else 'blank.pdf')
    c=Canvas(str(path),pagesize=(480,340),invariant=1)
    def text(x,y,t,size=12,face='Helvetica',color='#22243b'):
        c.setFont(face,size);c.setFillColor(HexColor(color));c.drawString(x,y,t)
    text(28,303,'ATLAS    /    03',12,'Helvetica-Bold');text(346,303,'SAMPLE    01 / 01',11)
    text(28,258,'Weekly orders',30,'Times-Bold')
    text(28,236,'Fulfilment team    /    sample data',12)
    if vector:
        for n,v in enumerate([16,27,21,34,29,41,49]):
            x=33+n*61
            c.setFillColor(HexColor('#7672af' if n==6 else '#373964'));c.roundRect(x,63,41,v*2.64,4,stroke=0,fill=1)
            text(x+11,72+v*2.64,str(v),12,'Helvetica-Bold')
            text(x+9,43,'MON TUE WED THU FRI SAT SUN'.split()[n],10)
    c.showPage();c.save()
    with pdf.open(path) as doc:
        page=doc[0]
        assert len(page.get_drawings())==(7 if vector else 0)
        return base64.b64encode(page.get_pixmap(matrix=pdf.Matrix(2,2)).tobytes('png')).decode()
if __name__=='__main__':
    f=Path(sys.argv[1])
    data=json.loads(f.read_text(encoding='utf8'))
    html=Path('desk.html').read_text(encoding='utf8')
    for flag,tag in [(False,'__BEFORE__'),(True,'__AFTER__')]:html=html.replace(tag,sample(f.parent,flag))
    (f.parent/'Relay.html').write_text(html.replace('__RUN__',json.dumps(data).replace('<','\\u003c')),encoding='utf8')


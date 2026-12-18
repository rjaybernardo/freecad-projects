"""freecadcmd scripts/two_rib_cuts.py • separate two-rib variant based on the v25 full build."""
from pathlib import Path
import sys,tempfile,csv,json,subprocess,itertools
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from layout_v25 import QtGui,DEFAULTS,export_letter,nest,readable_cutlists as pages
app=QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
stock=dict(DEFAULTS,AllowRotation=0)
w=root/'workshop/cabinet/v25'
out=w/'Two_Ribs'
out.mkdir(exist_ok=True)
with (w/'Full/CutSchedule.csv').open() as stream:
    parts={r['id']:dict(id=r['id'],part=r['part'],module=r['module'],finished_l=float(r['finished_l']),
           finished_w=float(r['finished_w']),blank_l=float(r['blank_l']),blank_w=float(r['blank_w']),
           bands=json.loads(r['bands']),thickness=18) for r in csv.DictReader(stream)}
for key in ['R03','R04']:del parts[key]
sheets=json.loads((w/'Full/Layout.json').read_text())
for i,(key,face) in enumerate([('R01','Front'),('R02','Rear')]):
    parts[key].update(part='Continuous_'+face+'_Rib',finished_l=1300.,blank_l=1300.)
    sheet=sheets[i]
    f=next(q for q in sheet['free'] if q['w']>=1303.2 and q['h']>=62.2)
    sheet['free'].remove(f)
    x,y,l,h,node=(f[k] for k in ('x','y','w','h','node'))
    sheet['cuts'].extend([
        dict(parent=node,axis='X',from_edge=1300.,at=round(x+1300,1),span=h,kerf=3.2,panel=key,region=[x,y,l,h]),
        dict(parent=node+'a',axis='Y',from_edge=59.,at=round(y+59,1),span=1300.,kerf=3.2,panel=key,region=[x,y,1300.,h])])
    sheet['panels'].append(dict(id=key,x=x,y=y,l=1300.,w=59.,rotated=False))
parts['C069']['part']='Divider__See_notch_detail'
last=nest([parts[p['id']] for p in sheets[-1]['panels'] if not p['id'].startswith('R')],stock)
assert len(last)==1
sheets[-1]=last[0]
# Replay all guillotine cuts on the trimmed stock. Both finished blanks and stock remnants are tracked.
def validate(sheet):
    blocks={(5.,5.,2430.,1210.)}
    for step in sheet['cuts']:
        reg=tuple(step['region'])
        assert reg in blocks,(step,blocks)
        blocks.remove(reg)
        j='XY'.index(step['axis'])
        d=step['from_edge']
        assert step['kerf']==3.2 and step['span']==reg[3-j] and abs(step['at']-reg[j]-d)<.001
        assert 0<d<reg[2+j]
        a=list(reg);b=list(reg)
        a[2+j]=d
        b[j]=round(step['at']+3.2,1)
        b[2+j]=round(reg[2+j]-d-3.2,1)
        blocks.add(tuple(a))
        if b[2+j]>0:blocks.add(tuple(b))
    for p in sheet['panels']:
        r=parts[p['id']]
        assert (r['blank_l'],r['blank_w'])==(p['l'],p['w']) and not p['rotated']
        assert round(r['finished_l']-sum(r['bands'][2:]),1)==p['l']
        assert round(r['finished_w']-sum(r['bands'][:2]),1)==p['w']
        blocks.remove(tuple(p[k] for k in ('x','y','l','w')))
    return len(blocks)
ids=[p['id'] for s in sheets for p in s['panels']]
assert sorted(ids)==sorted(parts) and len(ids)==104
notes={1:'R01 front rib • Reserve 1300 x 59. Band lower edge only. Verify stock before using the narrow remainder.',
       2:'R02 rear rib • Reserve 1300 x 59. Band lower edge only. Both ribs run continuously through the divider.',
       6:'C069 • See the divider detail. Check rib fit before notching. Dimensions reference the finished front edge.',
       8:'Revised sheet 8 • Follow only this map and saw sequence. Both TV ribs are now on sheets 1 and 2.'}
orig=pages.start
def start(title,subtitle,footer):
    return orig(title,subtitle,'V25   /   TWO-RIB OPTION   •   FIT STUDY   /   Letter landscape   •   Length parallel to grain   •   Verify before cutting')
pages.start=start
files=[]
for i,sheet in enumerate(sheets,1):
    validate(sheet)
    print('Sheet',i,len(sheet['panels']),'blanks',len(sheet['cuts']),'cuts')
    note=notes.get(i,'Verify actual stock and hardware before cutting. Use only the two-rib plan for this option.')
    with tempfile.TemporaryDirectory() as tmp:
        svg=pages.sheet_pack(Path(tmp),i,sheet,list(parts.values()),stock,8,'V25 TWO RIBS')
        for f in svg:
            text=f.read_text().replace('19.6 mm laminated plywood = assumed 18 mm core + 0.8 mm each face.','18 mm plyboard, laminated both faces. One panel per ID. Check the finished thickness.')
            text=text.replace('Measure actual board and hardware before cutting. Full notes remain in CutSchedule.csv.',note)
            text=text.replace('Numbers match the following parts table. Orange = edge band. Use table dimensions.', 'Orange = edge band. Numbers match the parts table. '+({1:'R01 is the continuous front support.',2:'R02 is the continuous rear support.',6:'Check C069 against the joint drawing.',8:'Sheet 8 has been rearranged.'}.get(i,'')))
            f.write_text(text)
        file=out/f'Sheet_{i:02}.pdf'
        export_letter(svg,file)
        files.append(file)
detail=w/'Support_Preview/TV_Support_Preview.pdf'
subprocess.run(['pdfunite',*files,detail,out/'Full_Cabinet_Two_Ribs.pdf'],check=True)

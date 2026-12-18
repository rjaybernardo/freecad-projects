"""Run via freecadcmd to regenerate only v26 saw layouts from the saved schedules."""
import csv,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from layout_v26 import print_packet,nest,DEFAULTS
s=root/'schedules/cabinet'
w=root/'workshop/cabinet/v26'
def rows(name):
    with (s/name).open() as f:
        return list(csv.DictReader(f))
full=rows('cut_list_v26.csv')
centre=rows('cut_list_makeup_v26.csv')
remaining=[r for r in full if r not in centre]
assert len(centre)==48 and len(remaining)==56 and len(full)==104
for label,parts in [('Makeup',centre),('Remaining',remaining),('Full',full)]:
    panels=[dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],
                 finished_l=float(r['Length_mm']),finished_w=float(r['Width_mm']),thickness=float(r['Thickness_mm']),
                 bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))) for r in parts]
    prepared=None
    if label=='Full':
        # Keep every printed location in the existing two-rib plan.
        base=root/'archive/v25'
        if not base.exists():base=root
        stock=dict(DEFAULTS,AllowRotation=0)
        parts={r['id']:r for r in panels}
        for r in full:
            parts[r['ID']].update(blank_l=float(r['Blank_L']),blank_w=float(r['Blank_W']))
        sheets=json.loads((base/'workshop/cabinet/v25/Full/Layout.json').read_text())
        for i,(key,face) in enumerate([('R01','Front'),('R02','Rear')]):
            sheet=sheets[i]
            f=next(q for q in sheet['free'] if q['w']>=1303.2 and q['h']>=62.2)
            sheet['free'].remove(f)
            x,y,l,h,node=(f[k] for k in ('x','y','w','h','node'))
            sheet['cuts'].extend([
                dict(parent=node,axis='X',from_edge=1300.,at=round(x+1300,1),span=h,kerf=3.2,panel=key,region=[x,y,l,h]),
                dict(parent=node+'a',axis='Y',from_edge=59.,at=round(y+59,1),span=1300.,kerf=3.2,panel=key,region=[x,y,1300.,h])])
            sheet['panels'].append(dict(id=key,x=x,y=y,l=1300.,w=59.,rotated=False))
        last=nest([parts[p['id']] for p in sheets[-1]['panels'] if not p['id'].startswith('R')],stock)
        assert len(last)==1
        sheets[-1]=last[0]
        prepared=sheets
    print_packet(panels,w/label,'v26_'+label,prepared)

"""Read-only geometry and cut plan checks. Run with freecadcmd."""
from pathlib import Path
import csv,json,itertools,shutil,tempfile
import FreeCAD as A
root=Path(__file__).resolve().parents[1]
w=root/'workshop/cabinet/v26'
def data(path):
    with path.open() as f:return list(csv.DictReader(f))
def boxes(model,rows):
    names={r['Object']:r['ID'] for r in rows}
    with tempfile.TemporaryDirectory() as tmp:
        doc=A.openDocument(shutil.copy2(root/'models/cabinet'/model,tmp))
        try:
            room=set(doc.Reference_Room.OutListRecursive) if doc.getObject('Reference_Room') else set()
            result={}
            for o in doc.Objects:
                if not o.isDerivedFrom('Part::Feature') or o in room:continue
                b=o.Shape.BoundBox
                assert o.Shape.isValid(),o.Name
                result[names.get(o.Name,o.Name)]=tuple(round(v,4) for v in [b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax])
            shapes={r['ID']:doc.getObject(r['Object']).Shape for r in rows}
            divider=shapes['C069']
            assert divider.isValid() and len(divider.Solids)==1
            assert abs(divider.Volume-(452*563.6*18-2*18*18*60))<.001
            for k,y in [('R01',126),('R02',306)]:
                assert result[k]==(390,1690,y,y+18,1222,1282)
                for j in ('C006','C028','C039','C069'):
                    assert shapes[k].common(shapes[j]).Volume<.001
                    assert shapes[k].distToShape(shapes[j])[0]<.001
            assert int(doc.Materials.get('B2'))==len(rows)
            hardware=data(root/'schedules/cabinet'/('hardware_makeup_v26.csv' if len(rows)==48 else 'hardware_cabinet_v26.csv'))
            for i,h in enumerate(hardware,2):
                assert doc.Hardware.get('A'+str(i))==h['Item']
                assert int(doc.Hardware.get('B'+str(i)))==int(h['Qty'])
            assert next(h['Qty'] for h in hardware if h['Item']=='TV rib end connections')=='4'
            for i,r in enumerate(rows,2):
                assert doc.CutList.get('A'+str(i))==r['ID']
                assert abs(float(doc.CutList.get('I'+str(i)))-float(r['Blank_L']))<.001
            return result
        finally:A.closeDocument(doc.Name)
full=data(root/'schedules/cabinet/cut_list_v26.csv')
first=data(root/'schedules/cabinet/cut_list_makeup_v26.csv')
assert len(full)==104 and len(first)==48
allbox=boxes('Bedroom_Cabinet_Modern_v26.FCStd',full)
centre=boxes('Makeup_TV_v26.FCStd',first)
assert all(allbox[k]==b for k,b in centre.items())
for r in full:
    b=allbox[r['ID']]
    assert sorted(round(b[j+1]-b[j],3) for j in (0,2,4))==sorted([float(r['Length_mm']),float(r['Width_mm']),18]),r
    a,c,e,f=map(int,r['Bands_L1_L2_W1_W2'].split())
    assert abs(float(r['Length_mm'])-float(r['Blank_L'])-e-f)<.001
    assert abs(float(r['Width_mm'])-float(r['Blank_W'])-a-c)<.001
def clash(b,q):
    return all(min(b[j+1],q[j+1])-max(b[j],q[j])>.001 for j in (0,2,4))
for k in [r['ID'] for r in first]:
    for j,q in allbox.items():assert k==j or {k,j} in ({"R01","C069"},{"R02","C069"}) or not clash(centre[k],q),(k,j)
for i,base in enumerate((41,54,59,64)):
    moving={f'C{x:03}' for x in [*range(base,base+5),102+i]}|{f'M0{i+1}'}|{k for k in centre if k.startswith(f'Motion_D{i+3}_')}
    for k in moving:
        b=list(centre[k])
        b[2]-=350
        for j,q in allbox.items():assert j in moving or not clash(b,q),(k,j)
assert centre['C053'][2]-centre['C105'][3]==3
assert round(centre['C040'][4]-centre['C053'][5],3)==10
plans={}
for name,count in [('Makeup',4),('Remaining',5),('Full',8)]:
    sheets=json.loads((w/name/'Layout.json').read_text())
    assert len(sheets)==count
    schedule=data(w/name/'CutSchedule.csv')
    plans[name]={r['id'] for r in schedule}
    assert len(plans[name])==len(schedule)==sum(len(sheet['panels']) for sheet in sheets)
    for r in schedule:
        p=sheets[int(r['Sheet'])-1]['panels'][int(r['Number'])-1]
        ref=next(q for q in full if q['ID']==r['id'])
        assert p['id']==r['id'] and not p['rotated']
        for key,axis in [('L','l'),('W','w')]:
            assert p[axis]==float(ref['Blank_'+key])==float(r['blank_'+axis])
        assert p['x']>=5 and p['y']>=5 and p['x']+p['l']<=2435.001 and p['y']+p['w']<=1215.001
    if name=='Full':
        assert sum(len(sheet['cuts']) for sheet in sheets)==171
        assert sheets[7]['cuts'][0]['panel']=='SPLIT'
        assert (w/'Full_Cut_Sheets.pdf').read_bytes()==(w/'Plan_B.pdf').read_bytes()
    for sheet in sheets:
        for cut in sheet['cuts']:
            if cut['panel']=='SPLIT':
                assert name=='Full' and sheet is sheets[7] and cut is sheet['cuts'][0]
                assert cut['region']==[5,5,2430,1210] and cut['axis']=='X'
                assert (cut['from_edge'],cut['at'],cut['span'],cut['kerf'])==(1200,1205,1210,3.2)
                assert all(p['x']+p['l']<=1205.001 for p in sheet['panels'])
                continue
            axis='XY'.index(cut['axis'])
            ref=next(p for p in sheet['panels'] if p['id']==cut['panel'])
            assert cut['kerf']==3.2
            assert cut['from_edge']==ref['lw'[axis]]
            assert abs(cut['from_edge']+cut['region'][axis]-cut['at'])<.001
        for p,q in itertools.combinations(sheet['panels'],2):
            assert max(p['x']-q['x']-q['l'],q['x']-p['x']-p['l'],p['y']-q['y']-q['w'],q['y']-p['y']-p['w'])>=3.2-.001
assert plans['Makeup']=={r['ID'] for r in first}
assert not plans['Makeup'] & plans['Remaining']
assert plans['Makeup']|plans['Remaining']==plans['Full']=={r['ID'] for r in full}
print('PASS • 48 centre + 56 later = 104 panels. Four 350 mm sweeps clear. Fixed grain, 3.2 mm kerf and 5 mm trim checked.')

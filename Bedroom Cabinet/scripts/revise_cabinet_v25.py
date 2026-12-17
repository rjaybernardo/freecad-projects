"""Run with freecadcmd. Start from a disposable copy of the archived v24 assembly."""
import FreeCAD as A, Part
from pathlib import Path
import tempfile,sys,shutil,csv,itertools
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from layout_v25 import print_packet
old=root/'archive/revisions'
if not (old/'models/cabinet/Bedroom_Cabinet_Modern_v24.FCStd').exists():old=root
w=root/'workshop/cabinet/v25'
s=root/'schedules/cabinet'
m=root/'models/cabinet'
w.mkdir(parents=True,exist_ok=True)
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
def write(path,rows):
    with path.open('w',newline='') as f:
        a=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        a.writeheader()
        a.writerows(rows)
def sheet(o,rows,n):
    for i,r in enumerate(rows,2):
        for c,v in zip('ABCDEFGHIJKLM',r.values()):
            o.set(c+str(i),str(v) if c in n else "'"+str(v))
def make(d):
    orig=read(old/'schedules/cabinet/cut_list_v24.csv')
    rows={r['ID']:r for r in orig}
    ids={r['id'] for r in read(old/'workshop/cabinet/v24_per_sheet/Makeup_Only.csv')}|set('C006 C028 C045 C058 C063 C068 D01'.split())
    def obj(k):return d.getObject(rows[k]['Object'])
    d.Label=d.Bedroom_Cabinet_v16.Label='Bedroom Cabinet v25'
    for k in list(rows):
        if k.startswith('P') or k=='S01':
            d.removeObject(obj(k).Name)
            del rows[k]
    for k,x in [('C006',372),('C028',1690)]:
        o=obj(k)
        o.Height=2080
        o.Width=434
        o.Placement=A.Placement(A.Vector(x,18,0),A.Rotation())
        d.Centre_TV_Makeup.addObject(o)
        rows[k].update(Module='Centre_TV_Makeup',Part='Shared_End_'+('Left' if x==372 else 'Right'),Note='Floor to 2080. Front edge Y18. Reuse for future wardrobe. Band front.')
    for k in ('C001','C002','C024','C025'):
        obj(k).Length=372
        if k in ('C024','C025'):obj(k).Placement.Base+=A.Vector(18,0,0)
        rows[k]['Note']='372 rail outside the floor-standing centre. Fit end ties between rails.'
    for k,dx in [('C004',-18),('C026',18)]:
        obj(k).Placement.Base+=A.Vector(dx,0,0)
        rows[k]['Note']='Inside the shortened wardrobe plinth, flush to shared end.'
    obj('C053').Shape=Part.makeBox(464,389,18,A.Vector(1208,63,672.4))
    rows['C053']['Note']='Band front. Set finished front 63 behind drawer face for 3 clearance to C105.'
    rail=d.addObject('Part::Box','Vanity_Rear_Rail')
    rail.Length,rail.Width,rail.Height=800,18,80
    rail.Placement.Base=A.Vector(390,434,620.4)
    d.Centre_TV_Makeup.addObject(rail)
    rows['D01']=dict(rows['C040'],ID='D01',Object=rail.Name,Part=rail.Name,Note='Band lower edge. Fit upright under desktop against both backs. Check joints and fasteners.')
    for k in ('C016','C021','C045','C058','C063','C068'):
        o=obj(k)
        b=o.Shape.BoundBox
        shape=Part.makeBox(b.XLength+1,b.YLength+1,18,A.Vector(b.XMin-.5,b.YMin-.5,b.ZMin-18))
        if o.TypeId=='Part::Box':
            o.Length,o.Width,o.Height=b.XLength+1,b.YLength+1,18
            o.Placement.Base=A.Vector(b.XMin-.5,b.YMin-.5,b.ZMin-18)
        else:o.Shape=shape
        o.Label=k+' • solid plyboard bottom'
        rows[k]['Note']='Flush under box, between sides, front and back. Dry-fit before fixing. Check slide screw locations.'
    d.recompute()
    for i,(k,r) in enumerate(rows.items(),2):
        o=obj(k)
        b=o.Shape.BoundBox
        L,W,T=sorted([round(a,3) for a in (b.XLength,b.YLength,b.ZLength)],reverse=True)
        if W==18 and T<18:W,T=T,W
        assert T==18 and o.Shape.isValid() and abs(o.Shape.Volume-L*W*T)<.01,(k,T,o.Shape.Volume,L,W)
        if abs(float(r['Length_mm'])-W)<.001 and abs(float(r['Width_mm'])-L)<.001:L,W=W,L
        a,b,c,e=map(int,r['Bands_L1_L2_W1_W2'].split())
        r.update(Material='Plyboard 3/4 in double laminated',Length_mm=L,Width_mm=W,Thickness_mm=18,Blank_L=round(L-c-e,2),Blank_W=round(W-a-b,2))
        if 'CutListRow' in o.PropertiesList and isinstance(o.CutListRow,int):o.CutListRow=i
    hw=read(old/'schedules/cabinet/hardware_cabinet_v24.csv')
    hw[10].update(Item='350 mm side-mount slide pair, centre, candidate',Note='382 sides. Allow 12.7 each side. Check actual drawing, setback, loaded weight and screw positions before purchase.')
    hw[13].update(Item='Solid plyboard drawer bottom fixing set',Note='Confirm edge fixing and slide screw clearance on one loaded drawer first.')
    hw[14].update(Item='Shared ends and rear rail connection kit',Qty='1',Note='Fix top, backs, sides and D01. Confirm joint capacity, squareness and wall restraint.')
    hw[6]['Note']='Centre 500 wide at 70 high. Future wardrobe plinths each 372 wide at 80 high.'
    first=[r.copy() for j,r in enumerate(hw) if j not in [2,3,7,8,9,11]]
    for j,n in [(2,2),(3,4),(4,1),(7,4)]:first[j]['Qty']=str(n)
    first[2]['Note']='Four lights in the centre drawers. Test one first.'
    first[4]['Note']='One 500 wide plinth at 70 high under tower.'
    centre=[r for k,r in rows.items() if k in ids]
    rest=[r for k,r in rows.items() if k not in ids]
    for name,rr,hh in [('cabinet',list(rows.values()),hw),('makeup',centre,first)]:
        write(s/('cut_list_'+('' if name=='cabinet' else 'makeup_')+'v25.csv'),rr)
        write(s/('hardware_'+name+'_v25.csv'),hh)
    write(w/'LED_Order.csv',hw[:6])
    for file in ['Mounts.csv','Bed_Mounts.csv','Bed_LED_Order.csv']:
        shutil.copy2(old/'workshop/cabinet/v24_per_sheet'/file,w/file)
    def tables(doc,rr,hh):
        for name,table,n in [('CutList',rr,'DFGHIJ'),('Hardware',hh,'B'),('Materials',[dict(Material=rr[0]['Material'],Count=len(rr),Blank_m2=round(sum(float(r['Blank_L'])*float(r['Blank_W']) for r in rr)/1e6,4))],'BC')]:
            sh=doc.getObject(name)
            if sh is None:sh=doc.addObject('Spreadsheet::Sheet',name)
            else:sh.clearAll()
            for c,k in zip('ABCDEFGHIJKLM',table[0]):
                sh.set(c+'1',"'"+k)
                sh.setColumnWidth(c,260 if c in ('B','C','E','L','M') else 110)
            sheet(sh,table,n)
        doc.recompute()
        assert all('Invalid' not in o.State for o in doc.Objects)
    tables(d,list(rows.values()),hw)
    solids=[o for o in d.Objects if o.isDerivedFrom('Part::Feature') and o not in d.Reference_Room.OutListRecursive]
    for k in rows:
        a=obj(k)
        for o in solids:
            if a!=o and a.Shape.BoundBox.intersect(o.Shape.BoundBox):
                assert a.Shape.common(o.Shape).Volume<.01,(k,o.Name)
    d.saveAs(str(m/'Bedroom_Cabinet_Modern_v25.FCStd'))
    stage=A.newDocument('Makeup_v25')
    stage.Label='Makeup and TV v25 • stage 1'
    groups={}
    names={r['Object']:r for r in centre}
    for o in solids:
        if o.Name in names or o.Name.startswith(('TV_Screen','TV_Foot','Mirror_','Motion_D3','Motion_D4','Motion_D5','Motion_D6')):
            r=names.get(o.Name)
            g=r['Module'] if r else 'Fittings'
            if g not in groups:groups[g]=stage.addObject('App::DocumentObjectGroup',g)
            part=stage.addObject('Part::Feature',o.Name)
            part.Label=(r['ID']+' • '+r['Part']) if r else o.Label
            part.Shape=o.Shape.copy()
            groups[g].addObject(part)
    tables(stage,centre,first)
    stage.saveAs(str(m/'Makeup_TV_v25.FCStd'))
    A.closeDocument(stage.Name)
    for label,rr in [('Makeup',centre),('Remaining',rest),('Full',list(rows.values()))]:
        panels=[dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],finished_l=r['Length_mm'],finished_w=r['Width_mm'],thickness=18,bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))) for r in rr]
        print_packet(panels,w/label,'v25_'+label)
with tempfile.TemporaryDirectory() as tmp:
    d=A.openDocument(shutil.copy2(old/'models/cabinet/Bedroom_Cabinet_Modern_v24.FCStd',tmp))
    try:make(d)
    except Exception:
        import traceback
        traceback.print_exc()
        raise
    finally:A.closeDocument(d.Name)

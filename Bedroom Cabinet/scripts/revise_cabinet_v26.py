"""Run with freecadcmd. Start from a disposable copy of the archived v25 assembly."""
import FreeCAD as A, Part
from pathlib import Path
import tempfile,sys,shutil,csv,itertools
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))

old=root/'archive/v25'
if not (old/'models/cabinet/Bedroom_Cabinet_Modern_v25.FCStd').exists():old=root
w=root/'workshop/cabinet/v26'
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
    orig=read(old/'schedules/cabinet/cut_list_v25.csv')
    rows={r['ID']:r for r in orig}
    ids={r['id'] for r in read(old/'workshop/cabinet/v25/Makeup/CutSchedule.csv')}|set('C006 C028 C045 C058 C063 C068 D01'.split())
    def obj(k):return d.getObject(rows[k]['Object'])
    d.Label=d.Bedroom_Cabinet_v16.Label='Bedroom Cabinet v26'
    for k in ['R01','R02','R03','R04','C069']:
        d.removeObject(obj(k).Name)
    for k in ['R03','R04']:
        del rows[k]
        ids.discard(k)
    shape=Part.makeBox(18,452,563.6,A.Vector(1190,0,718.4))
    for k,face,y in [('R01','Front',126),('R02','Rear',306)]:
        rib=d.addObject('Part::Box','TV_Rib_Continuous_'+face)
        rib.Length,rib.Width,rib.Height=1300,18,60
        rib.Placement.Base=A.Vector(390,y,1222)
        rib.Label=k+' • continuous '+face.lower()+' rib'
        d.Centre_TV_Makeup.addObject(rib)
        d.recompute()
        assert abs(shape.common(rib.Shape).Volume-18*18*60)<.001
        shape=shape.cut(rib.Shape)
        rows[k].update(Object=rib.Name,Part='Continuous_'+face+'_Rib',Note='Upright. Band lower long edge. Centre '+str(y+9)+' from finished front. Verify end connections and divider bearing.')
    divider=d.addObject('Part::Feature','Divider_Notched')
    divider.Shape=shape
    divider.Label='C069 • top notches at 135 and 315'
    d.Centre_TV_Makeup.addObject(divider)
    rows['C069'].update(Object=divider.Name,Part='Divider_Notched',Note='Band front. Two nominal 18 wide by 60 deep open top notches through thickness. Centres 135 and 315 from finished front. Trial-fit.')
    rows['C039']['Note']='Solid ledge over two continuous upright ribs. Check TV bearing, restraint and ventilation.'
    d.recompute()
    for i,(k,r) in enumerate(rows.items(),2):
        o=obj(k)
        if k in ['R01','R02']:
            r.update(Length_mm=1300.,Blank_L=1300.)
        assert o.Shape.isValid() and len(o.Shape.Solids)==1,k
        assert abs(o.Shape.Volume-(float(r['Length_mm'])*float(r['Width_mm'])*18-(38880 if k=='C069' else 0)))<.01,k
        if 'CutListRow' in o.PropertiesList and isinstance(o.CutListRow,int):o.CutListRow=i
    hw=read(old/'schedules/cabinet/hardware_cabinet_v25.csv')
    for h in hw:
        if h['Item']=='TV rib end connections':
            h.update(Qty='4',Note='Two continuous ribs with two outer ends each. Check end joints, two notch seats and desktop support before loading.')
    assert len(rows)==104
    first=[r.copy() for j,r in enumerate(hw) if j not in [2,3,7,8,9,11]]
    for j,n in [(2,2),(3,4),(4,1),(7,4)]:first[j]['Qty']=str(n)
    first[2]['Note']='Four lights in the centre drawers. Test one first.'
    first[4]['Note']='One 500 wide plinth at 70 high under tower.'
    centre=[r for k,r in rows.items() if k in ids]
    rest=[r for k,r in rows.items() if k not in ids]
    for name,rr,hh in [('cabinet',list(rows.values()),hw),('makeup',centre,first)]:
        write(s/('cut_list_'+('' if name=='cabinet' else 'makeup_')+'v26.csv'),rr)
        write(s/('hardware_'+name+'_v26.csv'),hh)
    write(w/'LED_Order.csv',hw[:6])
    for file in ['Mounts.csv','Bed_Mounts.csv','Bed_LED_Order.csv']:
        shutil.copy2(old/'workshop/cabinet/v25'/file,w/file)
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
    d.saveAs(str(m/'Bedroom_Cabinet_Modern_v26.FCStd'))
    stage=A.newDocument('Makeup_v26')
    stage.Label='Makeup and TV v26 • stage 1'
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
    stage.saveAs(str(m/'Makeup_TV_v26.FCStd'))
    A.closeDocument(stage.Name)
with tempfile.TemporaryDirectory() as tmp:
    d=A.openDocument(shutil.copy2(old/'models/cabinet/Bedroom_Cabinet_Modern_v25.FCStd',tmp))
    try:make(d)
    except Exception:
        import traceback
        traceback.print_exc()
        raise
    finally:A.closeDocument(d.Name)

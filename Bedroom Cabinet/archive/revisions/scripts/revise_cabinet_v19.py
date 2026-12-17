"""Run through freecadcmd. All cabinet coordinates and panel dimensions in mm."""
import ast,csv,shutil,tempfile,sys
from pathlib import Path
import FreeCAD as A, Part
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import subprocess
from revise_cabinet_v17 import QtGui,DEFAULTS,nest,readable_cutlists,export_letter,write_csv
def print_packet(panels, workshop, revision):
    app = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    settings = dict(DEFAULTS, AllowRotation=0)
    workshop.mkdir(parents=True, exist_ok=True)
    sheets = nest(panels, settings)
    panel_by_id = {p["id"]: p for p in panels}
    paths, rows = [], []
    original_start = readable_cutlists.start

    def start(title, subtitle, footer):
        return original_start(title, subtitle, f"Letter landscape | Cabinet {revision} | L parallel to face grain")

    readable_cutlists.start = start
    try:
        with tempfile.TemporaryDirectory(dir=workshop) as folder:
            scratch = Path(folder)
            for index, sheet in enumerate(sheets, 1):
                pages = readable_cutlists.sheet_pack(scratch, index, sheet, panels, settings, len(sheets), f"Cabinet {revision}")
                pdf = workshop / f"Sheet_{index:02d}.pdf"
                export_letter(pages, pdf)
                paths.append(pdf)
                for number, placement in enumerate(sheet["panels"], 1):
                    assert not placement["rotated"]
                    rows.append(dict(Sheet=index, Number=number, Grain="L along sheet length",
                                     Rotated=False, **panel_by_id[placement["id"]]))
            combined = workshop / f"Cabinet_{revision}_Cut_List_Per_Plywood_Sheet.pdf"
            subprocess.run(["pdfunite", *map(str, paths), str(scratch / combined.name)], check=True)
            (scratch / combined.name).replace(combined)
    finally:
        readable_cutlists.start = original_start
    assert len(rows) == len(panels) == 96
    write_csv(workshop / "CutSchedule.csv", list(rows[0]), (row.values() for row in rows))
    print(f"{len(rows)} panels nested on {len(sheets)} sheets")



w=root/'workshop/cabinet/v19_per_sheet'
w.mkdir(exist_ok=True)
s=root/'schedules/cabinet'
models=root/'models/cabinet'
V=A.Vector
def read(f):
    with f.open() as stream:return list(csv.DictReader(stream))
def write(f,rows):
    with f.open('w',newline='') as stream:
        out=csv.DictWriter(stream,rows[0].keys(),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
def build(d):
    panels={}
    for row in read(w.parent/'v18_per_sheet/CutSchedule.csv'):
        if 'Grip_Strip' in row['object']:
            d.removeObject(row['object'])
            continue
        p={k:row[k] for k in ['id','object','part','module','note']}
        p.update({k:float(row[k]) for k in ['finished_l','finished_w','thickness']})
        p['bands']=ast.literal_eval(row['bands'])
        panels[p['id']]=p
    center=d.Centre_TV_Makeup
    tower=d.Drawer_Tower
    changed=set()
    def new(key,g,name,x,y,z,dx,dy,dz,t,note,bands=(0,0,0,0)):
        o=d.addObject('Part::Box',name)
        g.addObject(o)
        o.Length=dx
        o.Width=dy
        o.Height=dz
        o.Placement=A.Placement(V(x,y,z),A.Rotation())
        o.Label=key+' '+name.replace('_',' ')
        dims=[round(a,2) for a in (dx,dy,dz)]
        dims.remove(t)
        panels[key]=dict(id=key,object=o.Name,part=name,module=g.Name,note=note,
                         finished_l=max(dims),finished_w=min(dims),thickness=t,bands=list(bands))
        changed.add(o.Name)
        return o
    def obj(k):return d.getObject(panels[k]['object'])
    for i,(x,length) in enumerate([(390,800),(1209.6,480.4)]):
        for j,y in enumerate([135,315]):
            new('R0'+str(1+i*2+j),center,'TV_Rib_'+('Right' if i else 'Left')+('_Rear' if j else '_Front'),
                x,y-9,1220.4,length,18,60,18,'Upright. Check span and end bearing. Band lower edge.',(1,0,0,0))
    for k,x,y,z,l,b,h in [('TV_Screen',423.95,212.15,1339.5,1232.1,25.7,708.3),
        ('TV_Foot_Left',587.95,110.6,1300,35,228.8,39.5),('TV_Foot_Right',1457.05,110.6,1300,35,228.8,39.5)]:
        o=d.getObject(k)
        o.Placement=A.Placement(V(x,y,z),A.Rotation())
        o.Length=l
        o.Width=b
        o.Height=h
        changed.add(k)
    d.TV_On_Factory_Stand.Label='QA55QE1DAGXXP • stand envelope only'
    # Fixed grips. The desktop is the vanity L flange.
    def grip(key,g,x,l,z,kind):
        cap=kind=='C'
        new(key+'W',g,key+'_Web',x,42,z,l,19.6,60.4 if cap else 40.4,19.6,'Rear web of fixed '+kind)
        if key!='LV':
            new(key+'T',g,key+'_Top',x,19.6,z+(60.4 if cap else 40.4),l,42,19.6,19.6,'Upper return',(1,0,0,0))
        if cap:
            new(key+'B',g,key+'_Base',x,19.6,z,l,22.4,19.6,19.6,'Lower return',(1,0,0,0))
    grip('LV',center,390,800,660,'L')
    grip('LT',tower,1209.6,460.8,630.4,'L')
    grip('G1',tower,1209.6,460.8,198.3,'C')
    grip('G2',tower,1209.6,460.8,405.1,'C')
    for index,lo,hi,limit in [(41,598.4,660,656),(54,71.5,217.9,194.3),(59,258.7,424.7,401.1),(64,465.5,630.4,626.4)]:
        k='C%03d'%index
        old=obj(k)
        x=old.Shape.BoundBox.XMin
        d.removeObject(old.Name)
        name='Table_Drawer' if index==41 else 'Drawer_'+str(1+(index-54)//5)
        o=d.addObject('Part::Box',name+'_Square_Front')
        (center if index==41 else tower).addObject(o)
        o.Length=panels[k]['finished_l']
        o.Width=19.6
        o.Height=hi-lo
        o.Placement=A.Placement(V(x,0,lo),A.Rotation())
        panels[k].update(object=o.Name,finished_w=round(hi-lo,1),note='Square front. Band all edges.')
        changed.add(o.Name)
        for offset in (1,2,3):
            code='C%03d'%(index+offset)
            side=obj(code)
            h=round(limit-side.Shape.BoundBox.ZMin,1)
            side.Height=h
            panels[code].update(finished_w=h,note='Band top. Confirm slide height and fixings.')
            changed.add(side.Name)
    for n,k in enumerate(['C016','C021','C045','C058','C063','C068'],1):
        o=obj(k)
        p=panels[k]
        group=d.getObject(p['module'])
        b=o.Shape.BoundBox
        x,y,z=b.XMin,b.YMin,b.ZMin
        a,bdepth=round(b.XLength,1),round(b.YLength,1)
        o.Height=3
        o.Placement=A.Placement(V(x+0.5,y+0.5,z+18),A.Rotation())
        o.Length=a-1
        o.Width=bdepth-1
        o.Label=k+' ACP bottom'
        changed.add(o.Name)
        p.update(finished_l=round(max(a,bdepth)-1,1),finished_w=round(min(a,bdepth)-1,1),
                 thickness=3,note='ACP. 0.5 per edge trial gap. Deburr and retain.')
        prefix=o.Name.split('_Bottom')[0]+'_Bearer_'
        for tag,xx,yy,l,depth in [('L',x,y,20,bdepth),('R',x+a-20,y,20,bdepth),
                                 ('F',x+20,y,a-40,20),('B',x+20,y+bdepth-20,a-40,20)]:
            new('P'+str(n)+tag,group,prefix+tag,xx,yy,z,l,depth,18,18,'Flat perimeter support for '+k)
        if k=='C045':
            new('S01',center,'Table_Drawer_Center_Bearer',x+a/2-20,y+20,z,40,bdepth-40,18,18,
                'Flat between front and back bearers. Secure both ends.')
    d.recompute()
    d.Label='Bedroom Cabinet v19'
    d.Bedroom_Cabinet_v16.Label=d.Label
    solids=[o for o in d.Objects if o.isDerivedFrom('Part::Feature') and o not in d.Reference_Room.OutListRecursive]
    def check(shape,o,others):
        for q in others:
            if o!=q and shape.BoundBox.intersect(q.Shape.BoundBox):
                assert shape.common(q.Shape).Volume<0.01,(o.Name,q.Name)
    for o in solids:
        if o.Name in changed:
            assert o.Shape.isValid()
            check(o.Shape,o,solids)
    for g,prefixes,travel in [(tower,['Drawer_1_','Drawer_2_','Drawer_3_'],400),(center,['Table_Drawer_'],400),
                               (d.Wardrobe_Left_Hanging,['Drawer_1_','Drawer_2_'],350)]:
        for pre in prefixes:
            moving=[o for o in g.Group if o.Name.startswith(pre) and o in solids]
            assert len(moving)>=9,(pre,len(moving))
            fixed=[o for o in solids if o not in moving and not o.Name.startswith('Door')]
            for o in moving:
                b=o.Shape.BoundBox
                sweep=Part.makeBox(b.XLength,b.YLength+travel,b.ZLength,V(b.XMin,b.YMin-travel,b.ZMin))
                check(sweep,o,fixed)
    parts=sorted(panels.values(),key=lambda p:p['id'])
    wood=[p for p in parts if p['thickness']==19.6]
    for p in parts:
        p['blank_l']=round(p['finished_l']-sum(p['bands'][2:]),1)
        p['blank_w']=round(p['finished_w']-sum(p['bands'][:2]),1)
    def stock(p):return {19.6:'Laminated case',18:'Woodtek scrap',3:'ACP scrap'}[p['thickness']]
    cut=[dict(ID=p['id'],Module=p['module'],Part=p['part'],Qty=1,Material=stock(p),Length_mm=p['finished_l'],
              Width_mm=p['finished_w'],Thickness_mm=p['thickness'],Blank_L=p['blank_l'],Blank_W=p['blank_w'],
              Bands_L1_L2_W1_W2=' '.join(map(str,p['bands'])),Note=p['note'],Object=p['object']) for p in parts]
    hardware=read(s/'hardware_cabinet_v18.csv')
    hardware=[r for r in hardware if 'backing strip' not in r['Item']]
    for item,qty,note in [('ACP perimeter fixing and retention sets',6,'Four wood bearers per drawer. Trial edge retention and check slide screws.'),
        ('Vanity centre bearer end connections',2,'Dry-fit S01 between perimeter bearers.'),
        ('TV rib end connections',8,'Check panel bearing, divider and desktop load path.'),
        ('Fixed grip fixing sets',4,'Two L and two C grips. Verify clearances.'),
        ('TV anti-tip restraint',1,'Verify Samsung compatibility and structural backing.'),
        ('Cabinet anchorage set',1,'Verify wall framing and cabinet restraint separately.')]:
        hardware.append(dict(Item=item,Qty=qty,Note=note))
    write(s/'cut_list_v19.csv',cut)
    write(s/'hardware_cabinet_v19.csv',hardware)
    write(w/'Offcuts.csv',[r for r in cut if r['Thickness_mm']!=19.6])
    for name,rows in [('CutList',cut),('Materials',[dict(Material=t,Count=len(rr),Blank_m2=round(sum(r['Blank_L']*r['Blank_W'] for r in rr)/1e6,3)) for t in ['Laminated case','Woodtek scrap','ACP scrap'] if (rr:=[r for r in cut if r['Material']==t])]),('Hardware',hardware)]:
        if d.getObject(name):d.removeObject(name)
        sh=d.addObject('Spreadsheet::Sheet',name)
        d.Cut_List_Materials.addObject(sh)
        for j,key in enumerate(rows[0]):
            col=chr(65+j)
            sh.setColumnWidth(col,300 if key in ['Item','Module','Part','Object'] else 560 if key=='Note' else 135)
            sh.set(col+'1',"'"+key)
            for i,row in enumerate(rows,2):sh.set(col+str(i),str(row[key]) if isinstance(row[key],(float,int)) else "'"+str(row[key]))
    d.recompute()
    d.saveAs(str(models/'Bedroom_Cabinet_Modern_v19.FCStd'))
    print_packet(wood,workshop=w,revision='v19')
with tempfile.TemporaryDirectory() as tmp:
    file=shutil.copy2(models/'Bedroom_Cabinet_Modern_v18.FCStd',tmp)
    d=A.openDocument(file)
    try:build(d)
    except Exception:
        import traceback
        traceback.print_exc()
        raise
    finally:A.closeDocument(d.Name)

"""Run through freecadcmd. All cabinet coordinates and panel dimensions in mm."""
import ast,csv,shutil,tempfile,sys
from pathlib import Path
import FreeCAD as A, Part
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
import subprocess
from revise_cabinet_v17 import QtGui,DEFAULTS,nest,readable_cutlists,export_letter,write_csv
import random
def nest(panels,settings):
    sw,sh,trim,kerf=(round(settings[k]*10) for k in ['StockLength','StockWidth','Trim','Kerf'])
    usable=(sw-2*trim,sh-2*trim)
    items=[]
    for p in panels:
        assert abs(p['thickness']-18)<0.01,('Mixed stock',p)
        p['blank_l']=round(p['finished_l']-settings['EdgeBand']*sum(p['bands'][2:]),1)
        p['blank_w']=round(p['finished_w']-settings['EdgeBand']*sum(p['bands'][:2]),1)
        items.append((p,round(p['blank_l']*10),round(p['blank_w']*10)))
    rng=random.Random(20261115); best=None
    for trial in range(24):
        if trial==0:ordered=sorted(items,key=lambda z:z[1]*z[2],reverse=True)
        elif trial==1:ordered=sorted(items,key=lambda z:(max(z[1:]),min(z[1:])),reverse=True)
        else:ordered=sorted(items,key=lambda z:z[1]*z[2]*rng.uniform(.7,1.3),reverse=True)
        sheets=[]
        for p,l,w in ordered:
            choices=[]
            for si,sheet in enumerate(sheets):
                for ni,node in enumerate(sheet['free']):
                    for rotated,(pw,ph) in enumerate([(l,w),(w,l)] if settings['AllowRotation'] else [(l,w)]):
                        if pw<=node['w'] and ph<=node['h']:
                            choices.append(((node['w']*node['h']-pw*ph,min(node['w']-pw,node['h']-ph)),si,ni,rotated,pw,ph))
            if not choices:
                options=[(l,w,False)]
                if settings['AllowRotation']:options.append((w,l,True))
                valid=[v for v in options if v[0]<=usable[0] and v[1]<=usable[1]]
                assert valid,('Panel cannot fit stock',p['id'],l/10,w/10)
                sheet={'free':[{'x':trim,'y':trim,'w':usable[0],'h':usable[1],'node':'S'+str(len(sheets)+1)}], 'panels':[],'cuts':[]}
                sheets.append(sheet);pw,ph,rot=valid[0];choices=[((0,0),len(sheets)-1,0,rot,pw,ph)]
            _,si,ni,rotated,pw,ph=min(choices,key=lambda z:z[0])
            s=sheets[si];n=s['free'].pop(ni); x,y=n['x'],n['y'];rw,rh=n['w'],n['h'];nid=n['node']
            vertical=(rw-pw > rh-ph) if trial%2==0 else (rw*ph > rh*pw)
            def free(xx,yy,ww,hh,node):
                if ww>0 and hh>0:s['free'].append({'x':xx,'y':yy,'w':ww,'h':hh,'node':node})
            def cut(axis,at,span,child):
                region=[x,y,rw,rh] if child=='1' else ([x,y,pw,rh] if vertical else [x,y,rw,ph])
                s['cuts'].append({'parent':nid if child=='1' else nid+'a','axis':axis,'at':at/10,'span':span/10,'kerf':kerf/10,'panel':p['id'],'region':[v/10 for v in region]})
            if vertical:
                if rw>pw:cut('X',x+pw,rh,'1')
                if rh>ph:cut('Y',y+ph,pw,'2')
                free(x+pw+kerf,y,rw-pw-kerf,rh,nid+'b')
                free(x,y+ph+kerf,pw,rh-ph-kerf,nid+'c')
            else:
                if rh>ph:cut('Y',y+ph,rw,'1')
                if rw>pw:cut('X',x+pw,ph,'2')
                free(x,y+ph+kerf,rw,rh-ph-kerf,nid+'b')
                free(x+pw+kerf,y,rw-pw-kerf,ph,nid+'c')
            s['panels'].append({'id':p['id'],'x':x/10,'y':y/10,'l':pw/10,'w':ph/10,'rotated':bool(rotated)})
        score=(len(sheets),sum(len(s['cuts']) for s in sheets),-sum(max([f['w']*f['h'] for f in s['free']] or [0]) for s in sheets))
        if best is None or score<best[0]:best=(score,sheets)
    sheets=best[1]
    used=[]
    for si,s in enumerate(sheets,1):
        for p in s['panels']:
            assert p['x']>=trim/10 and p['y']>=trim/10
            assert p['x']+p['l']<=(sw-trim)/10+.001
            assert p['y']+p['w']<=(sh-trim)/10+.001
            used.append(p['id'])
            for q in s['panels']:
                if p is q:continue
                dx=max(q['x']-(p['x']+p['l']),p['x']-(q['x']+q['l']))
                dy=max(q['y']-(p['y']+p['w']),p['y']-(q['y']+q['w']))
                assert max(dx,dy)>=kerf/10-.001,('Kerf/overlap',p,q)
        for f in s['free']:
            for k in ['x','y','w','h']:f[k]/=10
    assert sorted(used)==sorted(p['id'] for p in panels)
    return sheets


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
                for page in pages:
                    page.write_text(page.read_text().replace('19.6 mm laminated plywood = assumed 18 mm core + 0.8 mm each face.', 'Woodtek 18 mm finished, both faces laminated. Check actual sheet.'))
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
    assert len(rows) == len(panels)
    write_csv(workshop / "CutSchedule.csv", list(rows[0]), (row.values() for row in rows))
    print(f"{len(rows)} panels nested on {len(sheets)} sheets")



w=root/'workshop/cabinet/v21_per_sheet'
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
    # Preserve v18 fitting allowance and full height moving boxes. Check the entire drawer group.
    # Moving L: square lip, 22.4 clear pocket, 19.6 rear web and lower return.
    for i,index in enumerate((41,54,59,64)):
        k='C%03d'%index
        old=obj(k)
        b=old.Shape.BoundBox
        name=old.Name.replace('Beveled','Square')
        group=center if i==0 else tower
        d.removeObject(old.Name)
        o=d.addObject('Part::Box',name)
        group.addObject(o)
        o.Length=b.XLength
        o.Width=19.6
        o.Height=b.ZLength
        o.Placement=A.Placement(V(b.XMin,0,b.ZMin),A.Rotation())
        panels[k].update(object=o.Name,note='Square edges. Band all four sides. Moving grip.')
        changed.add(o.Name)
        changed.update(obj('C%03d'%j).Name for j in range(index+1,index+4))
        code='C%d'%(102+i)
        web=obj(code)
        x=web.Shape.BoundBox.XMin
        span=round(web.Length.Value,1)
        top=web.Shape.BoundBox.ZMax
        web.Width=19.6
        web.Height=40.4
        web.Placement=A.Placement(V(x,42,top-40.4),A.Rotation())
        web.Label=code+' moving grip web'
        panels[code].update(finished_w=40.4,note='Moving rear web. Band top.',bands=[1,0,0,0])
        changed.add(web.Name)
        new('M0'+str(i+1),group,web.Name.replace('Grip_Strip','Grip_Return'),x,19.6,top-60,
            span,42,19.6,19.6,'Moving lower return. Attach to front and web.')
    # Convert the reference envelope to 18 finished, including both faces.
    # X stations keep outer module widths and slide clearances fixed.
    xs={19.6:18,370.4:372,1709.6:1708,2060.4:2062,409.6:408,1670.4:1672,
        1030.2:1031,1049.8:1049,1209.6:1208,21.6:20,368.4:370,32.1:30.5,51.7:48.5,
        338.3:341.5,357.9:359.5,422.3:420.7,1157.7:1159.3,1222.3:1220.7,1241.9:1238.7,
        1638.1:1641.3,1657.7:1659.3}
    ys={19.6:18,44.6:43,39.6:38,450.4:452,69.6:68,370.8:372.4,69.2:67.6,430:431.6,
        380.4:382,61.6:60,150.4:152}
    zs={99.6:98,2060.4:2062,1719.6:1718,1899.8:1898.2,469.2:467.6,399.2:397.6,699.2:697.6,
        1280.4:1282,720:718.4,89.6:88,670.8:672.4,919.6:918,1099.6:1098,2099.6:2098,
        2360.4:2362,656:654.4,233.9:232.3,440.7:439.1,646:644.4,1220.4:1222}
    d.recompute()
    for k,p in panels.items():
        o=obj(k)
        b=o.Shape.BoundBox
        bounds=[round(v,1) for v in (b.XMin,b.XMax,b.YMin,b.YMax,b.ZMin,b.ZMax)]
        x,X,y,Y,z,Z=[m.get(v,v) for v,m in zip(bounds,(xs,xs,ys,ys,zs,zs))]
        if k in ('C012','C017'):z,Z=b.ZMin,b.ZMax
        l,a,h=[round(v,1) for v in (X-x,Y-y,Z-z)]
        if k in ('C039','C053'):
            solid=Part.makeBox(l,a,h,V(x,y,z))
            if k=='C039':
                solid=solid.cut(Part.makeBox(762,10.5,6,V(409,49.75,z)))
            else:p['note']='Straight edge 60 mm behind drawer face.'
            o.Placement=A.Placement()
            o.Shape=solid
        else:
            o.Length=l
            o.Width=a
            o.Height=h
            o.Placement=A.Placement(V(x,y,z),A.Rotation())
        if k in ('C016','C021','C045','C058','C063','C068'):continue
        dims=[l,a,h]
        assert 18 in dims,(k,dims)
        dims.remove(18)
        p.update(finished_l=max(dims),finished_w=min(dims),thickness=18)
        changed.add(o.Name)
    for rail,x in [(d.Hanging_Rail,18),(d.Right_Hanging_Rail,1708)]:
        rail.Height=354
        rail.Placement.Base=V(x,235,1650)
    for o in d.Objects:
        if o.Name.startswith('Wardrobe_LED_Left'):o.Placement.Base+=V(1.6,0,0)
        if o.Name.startswith('Wardrobe_LED_Right'):o.Placement.Base+=V(-1.6,0,0)
    d.Vanity_LED_Profile.Placement.Base+=V(0,0,1.6)
    d.Mirror_4mm.Placement.Base+=V(0,1.6,0)
    d.recompute()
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
    d.Label='Bedroom Cabinet v21'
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
    for side,floor,expected in [('C042','C045',67),('C055','C058',159.7),('C060','C063',177.8),('C065','C068',156.7)]:
        assert abs(obj(side).Shape.BoundBox.ZMax-obj(floor).Shape.BoundBox.ZMax-expected)<0.01
    parts=sorted(panels.values(),key=lambda p:p['id'])
    def offcut(k):return k.startswith(('P','R','S')) or k in ('C016','C021','C045','C058','C063','C068')
    wood=[p for p in parts if not offcut(p['id'])]
    for p in parts:
        p['blank_l']=round(p['finished_l']-sum(p['bands'][2:]),1)
        p['blank_w']=round(p['finished_w']-sum(p['bands'][:2]),1)
    def stock(p):return {18:'Woodtek double-face',3:'ACP scrap'}[p['thickness']]
    cut=[dict(ID=p['id'],Module=p['module'],Part=p['part'],Qty=1,Material=stock(p),Length_mm=p['finished_l'],
              Width_mm=p['finished_w'],Thickness_mm=p['thickness'],Blank_L=p['blank_l'],Blank_W=p['blank_w'],
              Bands_L1_L2_W1_W2=' '.join(map(str,p['bands'])),Note=p['note'],Object=p['object']) for p in parts]
    hardware=read(s/'hardware_cabinet_v18.csv')

    hardware=[r for r in hardware if 'backing strip' not in r['Item']]
    for item,qty,note in [('Moving grip fixing sets',4,'Attach each L to its front and sides. Verify fastening and clearances on a sample.'),('ACP perimeter fixing and retention sets',6,'Four wood bearers per drawer. Trial edge retention and check slide screws.'),
        ('Vanity centre bearer end connections',2,'Dry-fit S01 between perimeter bearers.'),
        ('TV rib end connections',8,'Check panel bearing, divider and desktop load path.'),

        ('TV anti-tip restraint',1,'Verify Samsung compatibility and structural backing.'),
        ('Cabinet anchorage set',1,'Verify wall framing and cabinet restraint separately.')]:
        hardware.append(dict(Item=item,Qty=qty,Note=note))
    for r in hardware:
        r['Note']=r['Note'].replace('350.8','354').replace('381.2','384.4').replace('18.1 mm overlay','16.5 mm overlay').replace('8.1 mm overlay','6.5 mm overlay')
    write(s/'cut_list_v21.csv',cut)
    write(s/'hardware_cabinet_v21.csv',hardware)
    write(w/'Offcuts.csv',[r for r in cut if offcut(r['ID'])])
    for name,rows in [('CutList',cut),('Materials',[dict(Material=t,Count=len(rr),Blank_m2=round(sum(r['Blank_L']*r['Blank_W'] for r in rr)/1e6,3)) for t in ['Woodtek double-face','ACP scrap'] if (rr:=[r for r in cut if r['Material']==t])]),('Hardware',hardware)]:
        if d.getObject(name):d.removeObject(name)
        sh=d.addObject('Spreadsheet::Sheet',name)
        d.Cut_List_Materials.addObject(sh)
        for j,key in enumerate(rows[0]):
            col=chr(65+j)
            sh.setColumnWidth(col,300 if key in ['Item','Module','Part','Object'] else 560 if key=='Note' else 135)
            sh.set(col+'1',"'"+key)
            for i,row in enumerate(rows,2):sh.set(col+str(i),str(row[key]) if isinstance(row[key],(float,int)) else "'"+str(row[key]))
    d.recompute()
    d.saveAs(str(models/'Bedroom_Cabinet_Modern_v21.FCStd'))
    print_packet(wood,workshop=w,revision='v21')
    makeup_packet()
def makeup_packet():
    parts=[]
    for r in read(s/'cut_list_v21.csv'):
        if r['Module'] not in ('Centre_TV_Makeup','Drawer_Tower') or r['Thickness_mm']!='18':continue
        parts.append(dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],
                     finished_l=float(r['Length_mm']),finished_w=float(r['Width_mm']),thickness=18,
                     bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))))
    with tempfile.TemporaryDirectory() as tmp:
        print_packet(parts,workshop=Path(tmp),revision='v21_makeup')
        shutil.copyfile(Path(tmp)/'Cabinet_v21_makeup_Cut_List_Per_Plywood_Sheet.pdf',w/'Makeup_Only.pdf')
        shutil.copyfile(Path(tmp)/'CutSchedule.csv',w/'Makeup_Only.csv')
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        file=shutil.copy2(models/'Bedroom_Cabinet_Modern_v18.FCStd',tmp)
        d=A.openDocument(file)
        try:build(d)
        except Exception:
            import traceback
            traceback.print_exc()
            raise
        finally:A.closeDocument(d.Name)

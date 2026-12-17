"""Update the saved v22 LED geometry and all related schedules. Run in freecadcmd."""
from pathlib import Path
import FreeCAD as A, Part
import sys,shutil,tempfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from motion_v24 import bar,swept
from revise_cabinet_v21 import read,write,print_packet,models,s,V
w=root/'workshop/cabinet/v24_per_sheet'
w.mkdir(exist_ok=True)
def build(d):
    d.Label=d.Bedroom_Cabinet_v16.Label='Bedroom Cabinet v24'
    g=d.Wardrobe_LED
    for old in list(g.Group):d.removeObject(old.Name)
    g.Label='Twelve removable motion lights • trial footprints'
    frames=[]
    mount=[]
    # Trial section 40 wide x 15 thick. Reserve 2 additional mm for a removable magnetic mounting system.
    for tag,key,length,x in [('U1','C075',300,195),('U2','C081',500,719.5),
                              ('U3','C081',500,1360.5),('U4','C089',300,1885),
                              ('W1','C006',500,372),('W2','C028',500,1708)]:
        def part(label,shape):
            o=d.addObject('Part::Feature','Motion_'+tag+'_'+label)
            o.Label=tag+' '+label+' • '+str(length)+' mm'
            o.Shape=shape
            g.addObject(o)
            frames.append(o)
        if tag.startswith('U'):
            def shape(u,y,t,l,a,h):
                return Part.makeBox(l,a,h,V(x-length/2+u,80+y,2362-t-h))
        else:
            def shape(u,y,t,l,a,h):
                return Part.makeBox(h,a,l,V(x-t-h if tag=='W1' else x+t,80+y,960+u))
        for n,u in enumerate([20,length-60],1):
            part('Mount'+str(n),shape(u,5,0,40,30,2))
        part('Body',shape(0,0,2,length,40,13))
        part('Diffuser',shape(32,4,15,length-40,32,2))
        part('Sensor',shape(6,11,15,18,18,2))
        mount.append(dict(ID=tag,Panel=key,Length_mm=length,Axis='X' if tag[0]=='U' else 'Z',
                      Centre_X=x,Centre_Y=100,Centre_Z=2362 if tag[0]=='U' else 1210,
                      Note='Mount face centre. Test motion and removal before bonding. Plate and sensor positions illustrative.'))
    moving=[]
    rows=read(s/'cut_list_v22.csv')
    for i,key in enumerate(['C013','C018','C042','C055','C060','C065'],1):
        panel=next(r for r in rows if r['ID']==key)
        b=d.getObject(panel['Object']).Shape.BoundBox
        xyz=tuple(round(t,1) for t in (b.XMax,b.YMin+165,b.ZMax-28))
        tag='D'+str(i)
        pieces=bar(d,g,tag,200,xyz,(0,1,0),(0,0,1),(1,0,0))
        frames.extend(pieces)
        moving.append((pieces,(0,-350 if i<3 else -400)))
        mount.append(dict(ID=tag,Panel=key,Length_mm=200,Axis='Y',Centre_X=xyz[0],Centre_Y=xyz[1],Centre_Z=xyz[2],
                          Note='Inside moving left wall. Sensor toward front. 65 from front, top 8 below rim. Trial only.'))
    write(w/'Mounts.csv',mount)
    d.recompute()
    assert abs(d.TV_Ledge.Shape.Volume-1300*452*18)<.01
    assert abs(d.Vanity_LED.Shape.BoundBox.XLength-716)<.01 and abs(d.Vanity_LED.Shape.BoundBox.ZLength-486)<.01
    assert abs(d.TV_Ledge.Shape.BoundBox.ZMin-d.Vanity_LED.Shape.BoundBox.ZMax-14)<.01
    solids=[o for o in d.Objects if o.isDerivedFrom('Part::Feature') and o not in d.Reference_Room.OutListRecursive]
    for o in frames+[d.TV_Ledge]:
        assert o.Shape.isValid()
        for q in solids:
            if o!=q and o.Shape.BoundBox.intersect(q.Shape.BoundBox):
                assert o.Shape.common(q.Shape).Volume<.01,(o.Name,q.Name)
    for (pieces,travel),front in zip(moving,['C012','C017','C041','C054','C059','C064']):
        front_obj=d.getObject(next(r['Object'] for r in rows if r['ID']==front))
        idx=['C012','C017','C041','C054','C059','C064'].index(front)-1
        group=[front_obj]+[d.getObject(r['Object']) for r in rows if idx>0 and r['ID'] in ['C%d'%(101+idx),'M0%d'%idx]]
        swept(pieces,[q for q in solids if q not in group and q not in pieces and not q.Name.startswith('Door')],travel)
    for r in rows:
        k=r['ID']
        if k in ['C013','C018','C042','C055','C060','C065']:r['Note']+=' Moving 200 mm bar on inside face. No routing.'
        if k in ('C006','C028'):r['Note']='Inner face. Vertical 500 removable light at Y100, Z960–1460. No routing.'
        if k in ('C075','C081','C089'):r['Note']='Centre one removable light per bay under top at Y100. Check hinges. No routing.'
        if k=='C069':r['Note']='Plain divider. Band front. Mirror frame mounts on back panels.'
        if k=='C039':r['Note']='Full 18 mm section. Plain underside with four supporting ribs. No light or groove.'
        if k in ['C037','C038']:r['Note']='Surface mirror frame. Trial-fit clips and leads. No drilling until actual set arrives.'
        if r['Note']:d.CutList.set('L'+str(rows.index(r)+2),"'"+r['Note'])
    light=[
      ('Mirror constant-light kit',1,'Four separately wired 800 mm strips. Manual switch. Prefer 4000 K, CRI 90+. Confirm cut marks and matched adapter.'),
      ('Mirror surface profile and opal cover',4,'Trial 16 x 8 outside. 716 mm twice and 454 mm twice. Check 12 mm internal width and 5 mm cavity.'),
      ('50 cm motion + rechargeable + magnetic, two-pack',2,'Four units. W1/W2 vertical in wardrobes and U2/U3 beneath centre overhead tops.'),
      ('30 cm motion + rechargeable + magnetic, two-pack',1,'Two units. U1/U4 under outer overhead tops.'),
      ('20 cm motion + rechargeable + magnetic, two-pack',3,'Six drawer interiors. Verify activation and clearance first.'),
      ('Magnetic mounting and charging kit check',12,'Confirm mounting plates and charge leads included per light. Trial fit before bonding. No separate door sensors.')]
    hw=[dict(Item=a,Qty=b,Note=c) for a,b,c in light]+read(s/'hardware_cabinet_v22.csv')[5:]
    for i,r in enumerate(hw,2):
        for key,col in zip(r,'ABC'):d.Hardware.set(col+str(i),str(r[key]) if key=='Qty' else "'"+str(r[key]))
    write(s/'cut_list_v24.csv',rows)
    write(s/'hardware_cabinet_v24.csv',hw)
    write(w/'LED_Order.csv',hw[:6])
    d.recompute()
    assert all('Invalid' not in o.State for o in d.Objects)
    assert len(frames)==60 and len(hw)==1+len(read(s/'hardware_cabinet_v22.csv'))
    d.saveAs(str(models/'Bedroom_Cabinet_Modern_v24.FCStd'))
    old=w.parent/'v22_per_sheet'
    for file in ['Offcuts.csv','CutSchedule.csv','Makeup_Only.csv','Full_Build/CutSchedule.csv','Full_Build/ACP.csv']:
        target=w/file
        target.parent.mkdir(exist_ok=True)
        table=read(old/file)
        notes={r['ID']:r['Note'] for r in rows}
        for r in table:
            if 'id' in r:r['note']=notes[r['id']]
        write(target,table)
    def layout(filename,folder,tag):
        source=read(w/filename)
        parts=[dict(id=r['id'],object=r['object'],part=r['part'],module=r['module'],note=r['note'],
                finished_l=float(r['finished_l']),finished_w=float(r['finished_w']),thickness=18,
                bands=list(map(int,r['bands'].strip('[]').split(',')))) for r in sorted(source,key=lambda r:r['id'])]
        print_packet(parts,workshop=folder,revision=tag)
    layout('CutSchedule.csv',w,'v24')
    layout('Full_Build/CutSchedule.csv',w/'Full_Build','v24_full')
    with tempfile.TemporaryDirectory() as tmp:
        layout('Makeup_Only.csv',Path(tmp),'v24_makeup')
        shutil.copyfile(Path(tmp)/'Cabinet_v24_makeup_Cut_List_Per_Plywood_Sheet.pdf',w/'Makeup_Only.pdf')
        shutil.copyfile(Path(tmp)/'CutSchedule.csv',w/'Makeup_Only.csv')
def main():
    with tempfile.TemporaryDirectory() as tmp:
        d=A.openDocument(shutil.copy2(models/'Bedroom_Cabinet_Modern_v22.FCStd',tmp))
        try:build(d)
        finally:A.closeDocument(d.Name)
main()

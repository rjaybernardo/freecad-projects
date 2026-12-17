"""Update the saved v21 LED geometry and all related schedules. Run in freecadcmd."""
from pathlib import Path
import FreeCAD as A, Part
import sys,shutil,tempfile
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from revise_cabinet_v21 import read,write,print_packet,models,s,V
w=root/'workshop/cabinet/v22_per_sheet'
w.mkdir(exist_ok=True)
def build(d):
    d.Label=d.Bedroom_Cabinet_v16.Label='Bedroom Cabinet v22'
    d.TV_Ledge.Shape=Part.makeBox(1300,452,18,V(390,0,1282))
    d.TV_Ledge.Label='C039 • plain TV ledge'
    g=d.Vanity_LED
    for o in list(g.Group):d.removeObject(o.Name)
    g.Label='Mirror frame • independent constant light'
    frames=[]
    # Face toward -Y. Two full-width heads with butt-jointed verticals.
    for side,x,z,l,h in [('Top',432,1252,716,16),('Bottom',432,782,716,16),
                         ('Left',432,798,16,454),('Right',1132,798,16,454)]:
        dx,dz=(0,2) if l>h else (2,0)
        def piece(suffix,shape):
            o=d.addObject('Part::Feature','Mirror_LED_'+side+'_'+suffix)
            o.Shape=shape
            g.addObject(o)
            frames.append(o)
        outer=Part.makeBox(l,8,h,V(x,444,z))
        bore=Part.makeBox(l-2*dx,6,h-2*dz,V(x+dx,444,z+dz))
        piece('Profile',outer.cut(bore).removeSplitter())
        piece('Diffuser',Part.makeBox(l-2*dx,1,h-2*dz,V(x+dx,444,z+dz)))
    d.recompute()
    assert abs(d.TV_Ledge.Shape.Volume-1300*452*18)<.01
    assert abs(g.Shape.BoundBox.XLength-716)<.01 and abs(g.Shape.BoundBox.ZLength-486)<.01
    assert abs(d.TV_Ledge.Shape.BoundBox.ZMin-g.Shape.BoundBox.ZMax-14)<.01
    solids=[o for o in d.Objects if o.isDerivedFrom('Part::Feature') and o not in d.Reference_Room.OutListRecursive]
    for o in frames+[d.TV_Ledge]:
        assert o.Shape.isValid()
        for q in solids:
            if o!=q and o.Shape.BoundBox.intersect(q.Shape.BoundBox):
                assert o.Shape.common(q.Shape).Volume<.01,(o.Name,q.Name)
    rows=read(s/'cut_list_v21.csv')
    for r in rows:
        k=r['ID']
        if k=='C006':r['Note']='Plain side. Wardrobe LED only, 900 high at Z710 to 1610, centreline 56 from front.'
        if k=='C069':r['Note']='Plain divider. Band front. Mirror frame mounts on back panels.'
        if k=='C039':r['Note']='Full 18 mm section. Plain underside with four supporting ribs. No light or groove.'
        if k in ['C037','C038']:r['Note']='Surface mirror frame. Trial-fit clips and leads. No drilling until actual set arrives.'
        if r['Note']:d.CutList.set('L'+str(rows.index(r)+2),"'"+r['Note'])
    light=[
      ('Mirror constant-light kit',1,'Four separately wired 800 mm strips. Manual switch. Prefer 4000 K, CRI 90+. Confirm cut marks and matched adapter.'),
      ('Mirror surface profile and opal cover',4,'Trial 16 x 8 outside. 716 mm twice and 454 mm twice. Check 12 mm internal width and 5 mm cavity.'),
      ('Independent wardrobe door-light kit',2,'One cuttable 1 m strip per door, target 900 mm. Door open ON, closed OFF. Include one sensor per kit.'),
      ('Wardrobe surface profile with diffuser',2,'900 mm each, existing nominal 10 x 6 outside. Verify strip and connector fit separately.'),
      ('Lighting accessory check',1,'Confirm clips, lead reach, compatible power supplies, manual control and accessible service space. No duplicate sensors.')]
    hw=[dict(Item=a,Qty=b,Note=c) for a,b,c in light]+read(s/'hardware_cabinet_v21.csv')[4:]
    for i,r in enumerate(hw,2):
        for key,col in zip(r,'ABC'):d.Hardware.set(col+str(i),str(r[key]) if key=='Qty' else "'"+str(r[key]))
    write(s/'cut_list_v22.csv',rows)
    write(s/'hardware_cabinet_v22.csv',hw)
    write(w/'LED_Order.csv',hw[:5])
    d.recompute()
    assert all('Invalid' not in o.State for o in d.Objects)
    d.saveAs(str(models/'Bedroom_Cabinet_Modern_v22.FCStd'))
    old=w.parent/'v21_per_sheet'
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
    layout('CutSchedule.csv',w,'v22')
    layout('Full_Build/CutSchedule.csv',w/'Full_Build','v22_full')
    with tempfile.TemporaryDirectory() as tmp:
        layout('Makeup_Only.csv',Path(tmp),'v22_makeup')
        shutil.copyfile(Path(tmp)/'Cabinet_v22_makeup_Cut_List_Per_Plywood_Sheet.pdf',w/'Makeup_Only.pdf')
        shutil.copyfile(Path(tmp)/'CutSchedule.csv',w/'Makeup_Only.csv')
def main():
    with tempfile.TemporaryDirectory() as tmp:
        d=A.openDocument(shutil.copy2(models/'Bedroom_Cabinet_Modern_v21.FCStd',tmp))
        try:build(d)
        finally:A.closeDocument(d.Name)
main()

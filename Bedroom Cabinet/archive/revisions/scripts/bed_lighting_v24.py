"""FreeCADCmd retrofit study from saved bed v9. Preserve the original and use only its physical reference geometry."""
import FreeCAD as App,Part,csv,shutil,tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0,str(root/'scripts'))
from motion_v24 import bar,check,swept
folder=root/'models/bed'
w=root/'workshop/cabinet/v24_per_sheet'
w.mkdir(exist_ok=True)
V=App.Vector
with tempfile.TemporaryDirectory() as t:
    src=App.openDocument(shutil.copy2(folder/'Bed_Wall_Unit_v9_B057_Recovery.FCStd',t))
    d=App.newDocument('Bed_Lighting_Study')
    d.Label='Bed v9 • lighting retrofit only'
    room=set(src.Reference_Room.OutListRecursive)
    fixed=d.addObject('App::DocumentObjectGroup','Existing_Bed')
    lamps=d.addObject('App::DocumentObjectGroup','Rechargeable_Bars')
    for o in src.Objects:
        if not o.isDerivedFrom('Part::Feature') or o.Name.startswith('LED_') or (o in room and o.Name!='Mattress_5x6'):continue
        f=d.addObject('Part::Feature',o.Name)
        fixed.addObject(f)
        f.Label=o.Label
        f.addProperty('App::PropertyString','PanelCode')
        f.PanelCode=str(getattr(o,'PartID',''))
        f.Shape=o.Shape.copy()
    App.closeDocument(src.Name)
    rows=[]
    frames=[]
    slides=[]
    def add(tag,key,l,centre,axis,width,normal,travel=(0,0)):
        pieces=bar(d,lamps,tag,l,centre,axis,width,normal)
        frames.extend(pieces)
        if any(travel):slides.append((pieces,travel,'B%03d'%(int(key[1:])-1)))
        rows.append([tag,key,l,*centre,'XYZ'[next(i for i,a in enumerate(axis) if a)],*travel])
    for i,x in enumerate([550.45,943.85,1342.15,1735.55],1):
        add('H'+str(i),'B%03d'%(63+i*2),300,(x,-2226,2045),(1,0,0),(0,1,0),(0,0,-1))
    for i,x in enumerate([326.8,1959.2]):
        add('T'+str(i+1),['B022','B049'][i],500,(x,-2226,1407.4),(0,0,1),(0,1,0),(2*i-1,0,0))
    lookup={getattr(o,'PanelCode',''):o for o in fixed.Group}
    for i,k in enumerate([11,16,39,44,89,105,121,143,159,175],1):
        key='B%03d'%k
        b=lookup[key].Shape.BoundBox
        z=round(b.ZMax-28,1)
        if k in (89,105,143,159):
            sign=1 if k in (89,105) else -1
            centre=(b.XMin+165 if sign==1 else b.XMax-165,b.YMax,z)
            add('D%02d'%i,key,200,tuple(round(x,1) for x in centre),(sign,0,0),(0,0,1),(0,1,0),(-sign*337,0))
        else:
            add('D%02d'%i,key,200,(round(b.XMax,1),round(b.YMax-165,1),z),(0,-1,0),(0,0,1),(1,0,0),(0,350 if k<50 else 450))
    d.recompute()
    assert len(rows)==16
    check(frames,list(fixed.Group)+frames)
    for pieces,travel,front in slides:swept(pieces,[q for q in list(fixed.Group)+frames if q!=lookup[front] and q not in pieces],travel)
    data=[['ID','Panel','Length mm','X','Y','Z','Axis','Travel X','Travel Y']]+rows
    with (w/'Bed_Mounts.csv').open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows(data)
    with (w/'Bed_LED_Order.csv').open('w',newline='') as f:csv.writer(f,lineterminator='\n').writerows([
        ['Select Motion sensor + Rechargeable + Magnetic','Cart quantity','Lights','Location'],
        ['20cm 2 pieces',5,10,'4 nightstands and 6 under bed'],['30cm 2 pieces',2,4,'Bridge lower compartments'],
        ['50cm 2 pieces',1,2,'Tall side doors below shelf']])
    sh=d.addObject('Spreadsheet::Sheet','Retrofit')
    for i,row in enumerate(data,1):
        for col,val in zip('ABCDEFGHI',row):
            sh.set(col+str(i),"'"+str(val))
            sh.setColumnWidth(col,145)
    d.recompute()
    d.saveAs(str(folder/'Bed_v9_Lighting_v24.FCStd'))
    App.closeDocument(d.Name)

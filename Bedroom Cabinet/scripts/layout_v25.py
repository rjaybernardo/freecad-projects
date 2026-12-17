"""V25 fixed-grain cutting sheets, derived from the v21 layout engine."""
import csv, shutil, tempfile, subprocess, random, json, readable_cutlists
from pathlib import Path
from PySide6 import QtCore, QtGui, QtSvg
DEFAULTS={'StockLength':2440.,'StockWidth':1220.,'Trim':5.,'Kerf':3.2,'EdgeBand':1.,'AllowRotation':1}
def export_letter(paths, filename):
    writer = QtGui.QPdfWriter(str(filename))
    writer.setResolution(300)
    writer.setPageSize(QtGui.QPageSize(QtGui.QPageSize.Letter))
    writer.setPageOrientation(QtGui.QPageLayout.Landscape)
    writer.setPageMargins(QtCore.QMarginsF(4, 4, 4, 4))
    painter = QtGui.QPainter(writer)
    assert painter.isActive(), filename
    try:
        for index, path in enumerate(paths):
            if index:
                assert writer.newPage()
            renderer = QtSvg.QSvgRenderer(str(path))
            assert renderer.isValid(), path
            width = min(writer.width(), writer.height() * 297 / 210)
            height = width * 210 / 297
            viewport = QtCore.QRectF((writer.width() - width) / 2,
                                    (writer.height() - height) / 2, width, height)
            renderer.render(painter, viewport)
    finally:
        painter.end()


def write_csv(path, fields, rows):
    with path.open("w", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)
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
                s['cuts'].append({'parent':nid if child=='1' else nid+'a','axis':axis,'from_edge':(at-region[0 if axis=='X' else 1])/10,'at':at/10,'span':span/10,'kerf':kerf/10,'panel':p['id'],'region':[v/10 for v in region]})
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
    (workshop/'Layout.json').write_text(json.dumps(sheets,indent=2))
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
                    page.write_text(page.read_text().replace('19.6 mm laminated plywood = assumed 18 mm core + 0.8 mm each face.', '3/4 in plyboard, both faces laminated. HOLD until confirmed 18 mm overall.'))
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

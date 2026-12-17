"""Letter landscape workshop drawings for the saved v19 schedules. Requires pycairo and pdfunite."""
import cairo as c,csv,subprocess
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
w=root/'workshop/cabinet/v19_per_sheet'
s=root/'schedules/cabinet'
parts=list(csv.DictReader((s/'cut_list_v19.csv').open()))
hw=list(csv.DictReader((s/'hardware_cabinet_v19.csv').open()))
def color(h):p.set_source_rgb(*[int(h[i:i+2],16)/255 for i in (0,2,4)])
ink='153449'
wood='dfad68'
dark='8e552d'
acp='26899a'
gray='536677'
def box(x,y,a,b,h):
    color(h);p.rectangle(x,y,a,b);p.fill()
def t(x,y,label,size=11,h=ink,b=0):
    color(h);p.select_font_face('DejaVu Sans',0,b);p.set_font_size(size)
    while p.text_extents(label).width>760-x:size-=.2;p.set_font_size(size)
    p.move_to(x,y);p.show_text(label)
def page(title,sub):
    box(0,0,792,612,'ffffff')
    t(32,40,title,23,ink,1)
    t(32,64,sub,12,gray)
    box(32,80,728,2,acp)
    t(32,590,'BEDROOM    /    CABINET V19      •      MILLIMETRES      /      MEASURE BEFORE CUTTING      •      DRAWINGS NOT TO SCALE',9,gray,1)
def lines(y,*args):
    for line in args:t(32,y,line,12);y+=20
def row(y,cols,values):
    box(32,y-14,728,20,'edf3f4')
    for x,v in zip(cols,values):t(x,y,str(v),10,ink,1)
def start(name):
    global doc,p
    doc=c.PDFSurface(str(w/(name+'.pdf')),792,612)
    p=c.Context(doc)
def end():p.show_page();doc.finish()
start('Drawer_Bottoms')
page('01   /   Six aluminum composite bottoms','Blue = 3 mm ACP     •     Ochre = 18 mm Woodtek perimeter     •     Brown = wide vanity centre support')
box(40,108,368,180,wood)
box(50,118,348,160,acp)
box(214,118,20,160,dark)
t(90,204,'C045',15,'ffffff',1);t(270,204,'C045',15,'ffffff',1)
t(40,310,'Underside   /   one continuous panel   /   front below',11)
t(435,120,'VANITY    •    PLAN',12,acp,1)
for i,m in enumerate(['Inside opening    735.4 × 360.8','P3L / R    360.8 × 20 along sides','P3F / B    695.4 × 20 between sides','S01    320.8 × 40 between crosspieces']):t(435,146+22*i,m,12)
box(438,243,292,5,acp)
for x in [438,576,714]:box(x,248,16,16,wood)
t(435,288,'Section   /   18 + 3 = 21 overall',11)
for i,v in enumerate([['Location','ACP ID','Qty','Trial panel W × D','Frame set'],['Wardrobe','C016, C021','2','285.6 × 359.8','P1, P2'],['Vanity','C045','1','734.4 × 359.8','P3 + S01'],['Tower','C058, C063, C068','3','395.2 × 359.8','P4, P5, P6']]):row(342+24*i,[42,180,365,430,625],v)
lines(452,'1   Check actual box widths and depth. The trial gap is 0.5 per edge. Measure the ACP and deburr edges.',
'2   Fit flat side rails first, then front and rear rails. Anchor the frame to the box and attach S01 at both ends.',
'3   Confirm retention compatible with the ACP finish and core. Keep slide screws clear. Test one loaded drawer',
'     through full travel and check sag and edge lift before repeating. Inspect completed wardrobe boxes separately.',
'4   The vanity has 26.6 clear above the ACP to the side top. Verify contents and the 47.6 high slide mounting face.')
end()
start('TV_Reinforcement')
page('02   /   Woodtek ribs below the TV ledge','Underside plan    /    front at top    /    C039 finished size 1300 × 450.4    /    10 mm tower gap stays open')
box(60,115,650,225,'f6ead6')
box(70,140,381,5,acp);t(468,144,'LED groove at 55',10,acp,1)
box(460,115,9.8,225,dark)
for i,y in enumerate([178,268]):
    for x,l,j in [(60,400,1),(469.8,240.2,3)]:
        box(x,y,l,9,wood)
        t(x+12,y+25,'R0'+str(i+j)+'    /    '+str(round(l*2,1))+' × 60 upright',11)
    t(718,y+8,str([135,315][i]),10)
for x in [158,610]:box(x,170,2,114,dark)
t(60,362,'Thin brown lines mark approximate stand limits. Confirm actual contact pads. Row centres from front at right.',11)
lines(398,'Fit one pair per bay. Confirm the 800 and 480.4 clear spans, bearing at all eight ends and secure attachment',
'to the ledge, cabinet sides and divider. Verify the desktop support independently of the tower. No load rating.',
'Allow 1 mm lower band on each rib. Check the mirror, end connections, wire exits, sensors and driver access.',
'LED recess below C039 starts 19 from the left, length 762, width 10.5, depth 6. Trial-fit the actual profile.',
'Samsung QA55QE1DAGXXP   /   1232.1 × 747.8 × 228.8 with stand. The niche leaves 33.95 per side and 32.2 above.',
'Hold TV installation until Samsung ventilation, TV restraint, anchoring and the support path are verified.')
end()
start('Drawer_Grip_Section')
page('03   /   Square drawer fronts and fixed grips','Side sections    /    front at left    /    dark pieces are drawer faces    /    keep the outside panels solid')
for x,label in [(80,'L   /   42 × 60'),(425,'C   /   42 × 80')]:
    t(x,116,label,15,acp,1)
    box(x+40,138,84,39.2,wood)
    box(x+84.8,177.2,39.2,80.8 if x==80 else 120.8,wood)
    if x==425:
        box(x+40,258,44.8,39.2,wood)
        box(x,138,39.2,39.2,dark)
    box(x,258,39.2,65,dark)
    t(x+137,220,'40.4 clear' if x==80 else '40.8 clear',13)
    t(x,344,'22.4 clear depth',11)
lines(381,'The desktop forms the vanity L cap. Fit LVW below it. Use LTT and LTW at the tower top. Fit G1 and G2',
'between stacked drawers. Each C has a full top, a rear web and a short lower return. Band exposed edges.',
'Grip underside elevations above floor    LV 660    LT 630.4    G1 198.3    G2 405.1. Allow 4 to moving box tops.',
'Front bottom elevations    C041 598.4    C054 71.5    C059 258.7    C064 465.5. All four edges square and banded.',
'Tower section    floor → 70 plinth → 620.4 case → 10 clear → 700.4 desktop underside. Leave the gap open.',
'Check finger access, slide fixing and full travel after dry-fit. No grip cuts in doors or outer sides.')
end()
start('Offcut_List')
page('04   /   Offcut cutting list','Use sound continuous stock. Match the IDs to the individual rows in Offcuts.csv. Qty counts individual blanks.')
groups={}
for r in parts:
    if r['Material']=='Laminated case':continue
    groups.setdefault(tuple(r[k] for k in ['Material','Thickness_mm','Length_mm','Width_mm','Blank_L','Blank_W']),[]).append(r['ID'])
cols=[38,178,223,355,471]
row(112,cols,['Stock / thickness','Qty','Finished L × W','Blank L × W','Labels'])
for i,((mat,th,l,b,bl,bw),ids) in enumerate(groups.items()):
    row(139+27*i,cols,[mat+' '+th,len(ids),l+' × '+b,bl+' × '+bw,' '.join(ids)])
lines(464,'Allow a measured saw kerf between blanks and clean damaged edges before measuring usable offcuts.',
'Case layouts assume 2440 × 1220 stock, 5 trim per edge, 4 kerf and 1 edge band. ACP and Woodtek are separate.',
'Case assumption     18 core + 0.8 laminate each face = 19.6. Woodtek offcuts assume 18 finished. Measure both.',
'If using 18 finished for the case, revise joinery, drawer spans and grip geometry before cutting the case sheets.',
'Actual offcut sizes are unknown. Grouped quantities do not guarantee yield. Use the longer dimension as L.')
end()
start('Hardware')
page('05   /   Hardware and fit checks','Candidate sizes only. Check manufacturer drawings against actual stock and fastening locations.')
for i,r in enumerate(hw):
    y=104+i*29
    t(32,y,r['Qty']+' × '+r['Item'],10,ink,1)
    t(48,y+12,r['Note'],9,gray)
end()
for name in ['Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Offcut_List','Hardware']:
    assert (w/(name+'.pdf')).exists()
subprocess.run(['pdfunite',*[w/(name+'.pdf') for name in ['Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Offcut_List','Hardware','Cabinet_v19_Cut_List_Per_Plywood_Sheet']],w/'Cabinet_v19_Workshop.pdf'],check=True)

"""Letter landscape workshop drawings for the saved v20 schedules. Requires pycairo and pdfunite."""
import cairo as c,csv,subprocess
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
w=root/'workshop/cabinet/v20_per_sheet'
s=root/'schedules/cabinet'
parts=list(csv.DictReader((s/'cut_list_v20.csv').open()))
hw=list(csv.DictReader((s/'hardware_cabinet_v20.csv').open()))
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
    t(32,590,'BEDROOM    /    CABINET V20      •      MILLIMETRES      /      MEASURE BEFORE CUTTING      •      DRAWINGS NOT TO SCALE',9,gray,1)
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
'4   The vanity has 67 clear above the ACP to the side top. Verify contents and the 88 high slide mounting face.')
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
page('03   /   Full-height boxes with moving grips','Section through vanity grip    /    front at left    /    all four square fronts and their grip pieces travel together')
box(58,102,290,39.2,wood)
box(58,189.2,39.2,156,dark)
box(142,149.2,39.2,80.8,dark)
box(97.2,230,84,39.2,wood)
box(97.2,283.2,250,6,acp)
box(97.2,289.2,40,36,wood)
t(191,128,'Desktop',11)
t(195,169,'4 above moving web',11)
t(195,188,'24 above square lip',11)
t(195,209,'C102    40.4 high',11)
t(195,252,'M01    42 deep',11)
t(195,308,'ACP on frame',11)
t(58,365,'22.4 pocket depth   /   20.4 behind lip',11,ink,1)
t(390,119,'CLEAR HEIGHT ABOVE ACP',13,acp,1)
for i,r in enumerate([['Drawer','v19','v20','Gain'],['Vanity','26.6','67.0','40.4'],['Top','116.3','156.7','40.4'],['Middle','97.8','177.8','80.0'],['Bottom','79.7','159.7','80.0']]):
    row_y=150+i*31
    box(383,row_y-15,375,23,'edf3f4')
    for x,label in zip([395,518,607,690],r):t(x,row_y,label,11,ink,1)
t(390,320,'Height measured at the side behind the grip.',11)
t(390,340,'The moving pocket occupies the front 42 of the box.',11)
lines(402,'Pair C102–C105 with M01–M04 in order from vanity to bottom, middle and top tower drawers. Fit between sides.',
'Use the full 19.6 board. Band the web top and all four square front edges. Keep outer sides and doors intact.',
'Front bottom elevations    C041 598.4    C054 71.5    C059 278.3    C064 485.1. Trial-fit one moving assembly.',
'Check finger access and fastening. The lower two and vanity openings are 24. The top opening is 34 to desktop.',
'Tower section    floor → 70 plinth → 620.4 case → 10 clear → 700.4 desktop underside. Keep the gap open.',
'Confirm runner holes and travel under load. The fixed v19 channels and v17 bevel machining are historical.')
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
subprocess.run(['pdfunite',*[w/(name+'.pdf') for name in ['Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Offcut_List','Hardware','Cabinet_v20_Cut_List_Per_Plywood_Sheet']],w/'Cabinet_v20_Workshop.pdf'],check=True)

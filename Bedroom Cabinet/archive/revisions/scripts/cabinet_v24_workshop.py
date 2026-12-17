"""Letter landscape workshop drawings for the saved v24 schedules. Requires pycairo and pdfunite."""
import cairo as c,csv,subprocess
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
w=root/'workshop/cabinet/v24_per_sheet'
s=root/'schedules/cabinet'
parts=list(csv.DictReader((s/'cut_list_v24.csv').open()))
hw=list(csv.DictReader((s/'hardware_cabinet_v24.csv').open()))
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
    t(32,590,'BEDROOM    /    CABINET V24      •      MILLIMETRES      /      MEASURE BEFORE CUTTING      •      DRAWINGS NOT TO SCALE',9,gray,1)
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
for i,m in enumerate(['Inside opening    738.6 × 364','P3L / R    364 × 20 along sides','P3F / B    698.6 × 20 between sides','S01    324 × 40 between crosspieces']):t(435,146+22*i,m,12)
box(438,243,292,5,acp)
for x in [438,576,714]:box(x,248,16,16,wood)
t(435,288,'Section   /   18 + 3 = 21 overall',11)
for i,v in enumerate([['Location','ACP ID','Qty','Trial panel W × D','Frame set'],['Wardrobe','C016, C021','2','292 × 363','P1, P2'],['Vanity','C045','1','737.6 × 363','P3 + S01'],['Tower','C058, C063, C068','3','401.6 × 363','P4, P5, P6']]):row(342+24*i,[42,180,365,430,625],v)
lines(452,'1   Check actual box widths and depth. The trial gap is 0.5 per edge. Measure the ACP and deburr edges.',
'2   Fit flat side rails first, then front and rear rails. Anchor the frame to the box and attach S01 at both ends.',
'3   Confirm retention compatible with the ACP finish and core. Keep slide screws clear. Test one loaded drawer',
'     through full travel and check sag and edge lift before repeating. Inspect completed wardrobe boxes separately.',
'4   The vanity has 67 clear above the ACP to the side top. Verify contents and the 88 high slide mounting face.')
end()
start('TV_Reinforcement')
page('02   /   Woodtek ribs below the TV ledge','Underside plan    /    front at top    /    C039 finished size 1300 × 452    /    10 mm tower gap stays open')
box(60,115,650,225,'f6ead6')
t(74,145,'Plain 18 mm underside across the entire span',12,ink,1)
box(460,115,9,225,dark)
for i,y in enumerate([178,268]):
    for x,l,j in [(60,400,1),(469,241,3)]:
        box(x,y,l,9,wood)
        t(x+12,y+25,'R0'+str(i+j)+'    /    '+str(round(l*2,1))+' × 60 upright',11)
    t(718,y+8,str([135,315][i]),10)
for x in [158,610]:box(x,170,2,114,dark)
t(60,362,'Thin brown lines mark approximate stand limits. Confirm actual contact pads. Row centres from front at right.',11)
lines(398,'Fit one pair per bay. Confirm the 800 and 482 clear spans, bearing at all eight ends and secure attachment',
'to the ledge, cabinet sides and divider. Verify the desktop support independently of the tower. No load rating.',
'Allow 1 mm lower band on each rib. Check the mirror, end connections, wire exits, sensors and driver access.',
'Leave C039 solid. All mirror lighting now mounts on the back panels around the mirror.',
'Samsung QA55QE1DAGXXP   /   1232.1 × 747.8 × 228.8 with stand. The niche leaves 33.95 per side and 32.2 above.',
'Hold TV installation until Samsung ventilation, TV restraint, anchoring and the support path are verified.')
end()
start('Drawer_Grip_Section')
page('03   /   Full-height boxes with moving grips','Section through vanity grip    /    front at left    /    all four square fronts and their grip pieces travel together')
box(58,105.2,290,36,wood)
box(58,189.2,36,156,dark)
box(142,149.2,36,84,dark)
box(94,233.2,84,36,wood)
box(94,283.2,250,6,acp)
box(94,289.2,40,36,wood)
t(191,128,'Desktop',11)
t(195,169,'4 above moving web',11)
t(195,188,'24 above square lip',11)
t(195,209,'C102    42 high',11)
t(195,252,'M01    42 deep',11)
t(195,308,'ACP on frame',11)
t(58,365,'24 pocket depth   /   22 behind lip',11,ink,1)
t(390,119,'CLEAR HEIGHT ABOVE ACP',13,acp,1)
for i,r in enumerate([['Drawer','v19','v24','Gain'],['Vanity','26.6','67.0','40.4'],['Top','116.3','156.7','40.4'],['Middle','97.8','177.8','80.0'],['Bottom','79.7','159.7','80.0']]):
    row_y=150+i*31
    box(383,row_y-15,375,23,'edf3f4')
    for x,label in zip([395,518,607,690],r):t(x,row_y,label,11,ink,1)
t(390,320,'Height measured at the side behind the grip.',11)
t(390,340,'The moving pocket occupies the front 42 of the box.',11)
lines(402,'Pair C102–C105 with M01–M04 in order from vanity to bottom, middle and top tower drawers. Fit between sides.',
'Use the same 18 board. Band the web top and all four square front edges. Keep outer sides and doors intact.',
'Front bottom elevations    C041 598.4    C054 71.5    C059 278.3    C064 485.1. Trial-fit one moving assembly.',
'Check finger access and fastening. The lower two and vanity openings are 24. The top opening is 34 to desktop.',
'Tower section    floor → 70 plinth → 620.4 case → 10 clear → 700.4 desktop underside. Keep the gap open.',
'Confirm runner holes and travel under load. The fixed v19 channels and v17 bevel machining are historical.')
end()
start('Offcut_List')
page('04   /   Offcut cutting list','Use sound continuous stock. Match the IDs to the individual rows in Offcuts.csv. Qty counts individual blanks.')
groups={}
for r in parts:
    if r['ID'][0] not in 'PRS' and r['Material']!='ACP scrap':continue
    groups.setdefault(tuple(r[k] for k in ['Material','Thickness_mm','Length_mm','Width_mm','Blank_L','Blank_W']),[]).append(r['ID'])
cols=[38,178,223,355,471]
row(112,cols,['Stock / thickness','Qty','Finished L × W','Blank L × W','Labels'])
for i,((mat,th,l,b,bl,bw),ids) in enumerate(groups.items()):
    row(139+27*i,cols,[('Woodtek' if th=='18' else 'ACP')+' '+th,len(ids),l+' × '+b,bl+' × '+bw,' '.join(ids)])
lines(464,'Allow a measured saw kerf between blanks and clean damaged edges before measuring usable offcuts.',
'Case layouts assume 2440 × 1220 stock, 5 trim per edge, 4 kerf and 1 edge band. ACP and Woodtek are separate.',
'Use one Woodtek stock throughout. Both laminate faces are included in the assumed 18 finished thickness.',
'Measure before cutting. Core and laminate gauges are unknown. Only the drawer bottoms use leftover 3 mm ACP.',
'Actual offcut sizes are unknown. Grouped quantities do not guarantee yield. Use the longer dimension as L.')
end()
orders=[]
for bed in (True,False):
    project='Bed cabinet' if bed else 'Wardrobe, TV and makeup cabinet'
    start('Bed_LED_Order' if bed else 'LED_Order')
    page(project+'   /   Order list','Select “Motion sensor + Rechargeable + Magnetic” for every bar. The cart quantity counts packs.')
    table=[('20cm 2 pieces',5,10,'4 nightstand drawers + 6 under the bed'),('30cm 2 pieces',2,4,'4 bridge doors, lower level'),('50cm 2 pieces',1,2,'2 tall side doors, lower level')] if bed else [('20cm 2 pieces',3,6,'2 wardrobe, 3 tower and 1 vanity drawer'),('30cm 2 pieces',1,2,'Outer overhead doors'),('50cm 2 pieces',2,4,'2 wardrobes + 2 centre overhead doors')]
    cols=[42,245,377,475]
    row(116,cols,['Select this option','Cart quantity','Lights','Location'])
    for i,r in enumerate(table):
        row(145+i*29,cols,r)
        orders.append([project,*r])
    if not bed:
        row(232,cols,['Constant light • 4 layers × 80 cm',1,'1 kit','Mirror only, separate listing'])
        orders.append([project,'Constant light - 4 layers x 80 cm',1,'1 kit','Mirror only'])
    t(34,271,'16 rechargeable lights' if bed else '12 rechargeable lights  +  1 mirror kit',17,acp,1)
    if bed:
        for i,(x,l) in enumerate([(46,84),(136,111),(253,111),(370,111),(487,111),(604,84)]):
            side=i in (0,5)
            box(x,296,l,131 if side else 90,wood)
            box(x+3,299,l-6,38,'faf4ea')
            box(x+3,342,l-6,82 if side else 41,'faf4ea')
            if side:box(x+8,347,5,66,acp)
            else:box(x+10,343,l-20,6,acp)
            t(x+18,372,'50 cm' if side else '30 cm',11,ink,1)
        t(176,413,'Teal bars light the lower level behind each door.',12,acp,1)
        lines(460,'The upper shelf may stay dark. No separate bedside or headboard bars are included.',
        'The ten 20 cm lights mount inside the moving drawer sides. See Bed_Mounts.csv for panel IDs.',
        'Verify actual openings in the finished furniture. Test the shortest drawer first.')
    else:
        lines(309,'Place the wardrobe bars vertically, 960–1460 above the floor. Centre each overhead bar under its top.',
        'All six drawer lights face inward and move with the box. Test the shallow vanity first.',
        'Keep the TV ledge solid. The mirror uses wired constant lighting on an independent manual switch.',
        'Prefer neutral 4000 K, CRI 90+. Confirm four leads, cut marks, connectors, adapter and access.',
        'If the kit lacks profiles, check fit before buying three 1 m lengths with opal covers.',
        'Profile cuts only: 716 twice and 454 twice. Trial section 16 × 8, cavity 12 × 5. Check actual strip size.')
    t(32,548,'Before buying in bulk, check daylight mode, timer, charging access, retention and included mounting plates.',11,dark,1)
    end()
with (w/'Order_By_Project.csv').open('w',newline='') as target:
    writer=csv.writer(target,lineterminator='\n')
    writer.writerow(['Project','Option','Cart quantity','Lights or kit','Location'])
    writer.writerows(orders)
start('Motion_Fit')
page('Drawer lighting   /   Both projects','V24     •     Section and side view of a moving drawer     •     Trial envelope only')
box(57,158,445,147,wood)
box(57,158,445,7,dark)
box(138,175,250,50,ink)
box(178,180,200,40,'ffdb8e')
box(146,188,22,22,acp)
t(57,134,'Front',11);t(137,134,'65 from front to bar',11);t(410,134,'Rear',11)
t(140,249,'200 mm   /   sensor toward front',12,ink,1)
t(62,289,'Inside face of drawer side',11)
box(580,146,24,152,wood);box(604,159,3,45,gray);box(607,159,17,45,ink);box(624,159,3,45,acp)
box(604,274,103,24,wood)
t(638,174,'8 below rim',11)
t(638,201,'17 projection',11)
t(577,319,'End view',11,ink,1)
lines(364,'Place the 200 mm bar on the inside wall, 65 behind the drawer front and 8 below the rim. Check plate spacing.',
'The model allows 40 mm width and 17 mm projection including mounts. Allow extra space to lift the lamp off.',
'The bars travel with the drawers. A fixed light above each drawer would conflict with the stacked boxes.',
'Test a sample with contents in place. Check detection when opening, timeout after closing and charging access.',
'Motion sensors can switch off while you are still. Test a wardrobe door and drawer before bonding any plates.',
'Avoid the non-sensor variant. Check the lamp manufacturer’s overhead mounting instructions and hinge clearances.',
'The separate mount tables give panel IDs and closed positions in the corresponding model coordinates.')
end()
start('Hardware')
page('05   /   Hardware and fit checks','Candidate sizes only. Check manufacturer drawings against actual stock and fastening locations.')
for i,r in enumerate(hw):
    y=104+i*25
    t(32,y,r['Qty']+' × '+r['Item'],10,ink,1)
    t(48,y+12,r['Note'],9,gray)
end()
for name in ['LED_Order','Motion_Fit','Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Offcut_List','Hardware']:
    assert (w/(name+'.pdf')).exists()
subprocess.run(['pdfunite',*[w/(name+'.pdf') for name in ['LED_Order','Motion_Fit','Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Offcut_List','Hardware','Cabinet_v24_Cut_List_Per_Plywood_Sheet']],w/'Cabinet_v24_Workshop.pdf'],check=True)

f=w/'Full_Build'
subprocess.run(['pdfunite',*[w/(n+'.pdf') for n in ('LED_Order','Motion_Fit','Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Hardware')],f/'Cabinet_v24_full_Cut_List_Per_Plywood_Sheet.pdf',f/'Full_Build.pdf'],check=True)

subprocess.run(['pdfunite',w/'Bed_LED_Order.pdf',w/'LED_Order.pdf',w/'Both_Orders.pdf'],check=True)

"""Letter landscape workshop drawings for the saved v26 schedules. Requires pycairo and pdfunite."""
import cairo as c,csv,subprocess
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
w=root/'workshop/cabinet/v26'
s=root/'schedules/cabinet'
parts=list(csv.DictReader((s/'cut_list_v26.csv').open()))
hw=list(csv.DictReader((s/'hardware_cabinet_v26.csv').open()))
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
    t(32,590,'BEDROOM    /    CABINET V26      •      MILLIMETRES      /      MEASURE BEFORE CUTTING      •      DRAWINGS NOT TO SCALE',9,gray,1)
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
start('Frame')
page('01   /   Makeup and TV centre     •     48 panels on 4 sheets','18 mm finished plyboard, laminated both sides    /    floor to top 2080    /    outside 1336    /    depth 470')
# Front elevation, floor at 530
def rect(x,z,l,h,fill):box(50+x*.197,530-(z+h)*.197,l*.197,h*.197,fill)
rect(0,0,1336,2080,'f9f3e9')
for x in [0,1318]:rect(x,0,18,2080,dark)
for z in [700.4,1282]:rect(18,z,1300,18,ink)
rect(818,718.4,18,563.6,wood)
rect(18,620.4,800,80,acp)
for z in (900,1080):rect(836,z,482,18,wood)
rect(818,0,500,690.4,wood)
for x in [818,1300]:rect(x,70,18,620.4,dark)
rect(818,0,500,70,dark)
for x,z,label in [(82,192,'TV bay   /   1300 clear'),(72,266,'C039   /   top 1300'),(83,319,'Mirror'),(225,319,'Shelves'),(66,384,'C040   /   top 718.4'),(85,401,'D01   •   at rear'),(79,458,'800 clear'),(228,468,'Tower')]:
    t(x,z,label,11,ink if z!=401 else 'ffffff',1)
t(50,110,'C006      /      shared floor ends      /      C028',11,dark,1)
for i,(head,notes) in enumerate([
('01    Square the frame',['Set C006 and C028 on the floor, 1300 apart inside.','Front edges sit 18 behind the closed drawer faces.','Join both 650 backs. Check diagonals and wall restraint.']),
('02    Fit the worktop and tower',['Set D01 against the backs from 620.4 to 700.4 high.','Fit C040 on the ends and rear support. Confirm joints.','Keep 10 clear above the tower. Fit C053 at setback 63.']),
('03    Set the TV ledge',['Fit the divider above the tower, 800 from the left inside.','Check both notch seats and all four outer connections.','Verify anchoring, ventilation and TV restraint before loading.']),
('04    Check stock before cutting',['Allow 3.2 mm kerf per cut and 1 mm band where marked.','Check 18 total including both faces. Layer gauges unknown.','Use the blank column. No added laminate allowance.'])]):
    y=127+108*i
    t(350,y,head,15,acp,1)
    for j,line in enumerate(notes):t(350,y+23+18*j,line,11)
t(32,563,'Build the wardrobes later with the Remaining plan. The Full plan includes this entire centre. Choose one route.',11,dark,1)
end()
start('Drawer_Bottoms')
page('02   /   Solid 18 mm drawer bottoms','One continuous plyboard panel in each drawer    /    seat flush with side bottoms    /    dimensions in mm')
for x,l,title in [(44,356,'Vanity    •    C045'),(480,206,'Tower    •    C058, C063, C068')]:
    box(x,130,l,182,dark)
    box(x+9,139,l-18,173,wood)
    t(x,116,title,13,ink,1)
    t(x+22,225,'18 mm double-faced',12,ink,1)
    t(x+22,245,'Front at bottom',11)
for i,r in enumerate([['Panel','Location','Qty','Blank L × W','Clear height'],['C045','Vanity',1,'738.6 × 364','70'],['C058 / C063 / C068','Tower, bottom to top',3,'402.6 × 364','162.7 / 180.8 / 159.7'],['C016 / C021','Future wardrobe only',2,'364 × 293','112']]):
    row(348+i*26,[40,210,378,437,596],r)
lines(469,'Fit the base between the sides, front and back. Seat the lower faces flush. No separate perimeter or centre strips.',
'Check actual internal width before cutting. Test edge fastening and position screws clear of the slide holes.',
'Centre slide candidate    350 long on 382 sides. Allow 12.7 per side. Check the actual manufacturer drawing.',
'Confirm load rating with the heavier base, available travel and clearance with the drawer light installed.')
end()
start('TV_Reinforcement')
page('03   /   Plyboard ribs below the TV ledge','Underside plan    /    front at top    /    C039 finished size 1300 × 452    /    10 mm tower gap stays open')
box(60,115,650,225,'f6ead6')
t(74,145,'Plain 18 mm underside across the entire span',12,ink,1)
box(460,115,9,225,dark)
for i,y in enumerate([178,268]):
    box(60,y,650,9,wood)
    t(73,y+25,'R0'+str(1+i)+'    /    1300 × 60 upright, continuous through C069',11)
    t(718,y+8,str([135,315][i]),10)
for x in [158,610]:box(x,170,2,114,dark)
t(60,362,'Thin brown lines mark approximate stand limits. Confirm actual contact pads. Row centres from front at right.',11)
lines(398,'Fit two continuous ribs. Verify both notch seats, all four end connections and secure attachment',
'to the ledge, cabinet sides and divider. Verify the desktop support independently of the tower. No load rating.',
'Allow 1 mm lower band on each rib. Check the mirror, end connections, wire exits, sensors and driver access.',
'Leave C039 solid. All mirror lighting now mounts on the back panels around the mirror.',
'Samsung QA55QE1DAGXXP   /   1232.1 × 747.8 × 228.8 with stand. The niche leaves 33.95 per side and 32.2 above.',
'Hold TV installation until Samsung ventilation, TV restraint, anchoring and the support path are verified.')
end()
start('Drawer_Grip_Section')
page('04   /   Full-height boxes with moving grips','Section through vanity grip    /    front at left    /    all four square fronts and their grip pieces travel together')
box(58,105.2,290,36,wood)
box(58,189.2,36,156,dark)
box(142,149.2,36,84,dark)
box(94,233.2,84,36,wood)
box(94,289.2,250,36,wood)
t(191,128,'Desktop',11)
t(195,169,'4 above moving web',11)
t(195,188,'24 above square lip',11)
t(195,209,'C102    42 high',11)
t(195,252,'M01    42 deep',11)
t(195,308,'18 solid bottom',11)
t(58,365,'24 pocket depth   /   22 behind lip',11,ink,1)
t(390,119,'CLEAR HEIGHT ABOVE BOTTOM',13,acp,1)
for i,r in enumerate([['Drawer','v24','v26','Gain'],['Vanity','67.0','70.0','3'],['Top','156.7','159.7','3'],['Middle','177.8','180.8','3'],['Bottom','159.7','162.7','3']]):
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
'Confirm runner holes and travel under load. Set C053 at 63 to leave 3 behind C105 at closure.')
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
page('Drawer lighting   /   Both projects','V26     •     Section and side view of a moving drawer     •     Trial envelope only')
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

start('Makeup_Hardware')
page('05   /   Makeup centre hardware','Stage 1 only     /     verify manufacturer drawings, fastener locations and loads before purchase')
for i,r in enumerate(csv.DictReader((s/'hardware_makeup_v26.csv').open())):
    y=111+i*37
    t(32,y,r['Qty']+' × '+r['Item'],12,ink,1)
    t(48,y+15,r['Note'],10,gray)
end()
def join(out,files):
    subprocess.run(['pdfunite',*files,out],check=True)
for label in ['Makeup','Remaining','Full']:
    maps=w/label/('Cabinet_v26_'+label+'_Cut_List_Per_Plywood_Sheet.pdf')
    if label=='Remaining':
        join(w/'Remaining.pdf',[maps])
        continue
    join(w/(label+'_Cut_Sheets.pdf'),[maps,w/'Divider_Joint.pdf'])
    sections=['Frame','Drawer_Bottoms','Drawer_Grip_Section','TV_Reinforcement','Divider_Joint','Makeup_Hardware','Motion_Fit']
    if label=='Full':sections[5:6]=['Hardware','LED_Order']
    join(w/(label+'.pdf'),[w/(n+'.pdf') for n in sections]+[maps])
join(w/'Both_Orders.pdf',[w/'Bed_LED_Order.pdf',w/'LED_Order.pdf'])

"""Create a letter landscape fit-study sheet using the six FreeCAD preview files."""
from pathlib import Path
import cairo as c
root=Path(__file__).resolve().parents[1]
out=root/'workshop/cabinet/v25/Support_Preview'
surface=c.PDFSurface(str(out/'TV_Support_Preview.pdf'),792,612)
p=c.Context(surface)
ink='193346'; teal='14686B'; orange='AC4D0D'; muted='405D6B'
def color(h):p.set_source_rgb(*[int(h[i:i+2],16)/255 for i in (0,2,4)])
def box(x,y,w,h,col):
    color(col);p.rectangle(x,y,w,h);p.fill()
def text(x,y,t,size=11,col=ink,bold=0):
    p.select_font_face('DejaVu Sans',0,bold);p.set_font_size(size);color(col);p.move_to(x,y);p.show_text(t)
    assert x+p.text_extents(t).width < 778,(x,t)
def photo(name,x,y,w,h):
    img=c.ImageSurface.create_from_png(str(root/'screenshots/tv_support_preview'/(name+'.png')))
    s=min(w/img.get_width(),h/img.get_height())
    p.save();p.translate(x+(w-img.get_width()*s)/2,y+(h-img.get_height()*s)/2)
    p.scale(s,s);p.set_source_surface(img,0,0);p.paint();p.restore()
box(0,0,792,612,'ffffff')
text(30,31,'BEDROOM CABINET    /    V25 FIT STUDY                                      PREVIEW ONLY    •    DIMENSIONS IN MM',10,teal,1)
text(29,63,'Two continuous supports under the TV ledge',24,ink,1)
box(30,78,732,1,teal)
photo('Continuous_Ribs',20,86,390,227)
photo('Exploded_Joint',415,86,338,227)
text(31,330,'01   /   Both ribs span the 1300 opening',13,orange,1)
text(414,330,'02   /   Joint detail with both ribs lifted',13,teal,1)
text(31,350,'Each finished rib is 1300 × 60 × 18, standing on edge.',11)
text(414,350,'The divider stays full height between the notches.',11)
text(31,377,'C069   /   Side view of the upper edge',12,teal,1)
x0=41;s=.85;y=416
for a in (135,315):
    x=x0+s*a
    box(x-.5,399,1,74,orange)
    text(x-30,396,str(a)+' centre',10,orange,1)
box(x0,y,452*s,69,teal)
for a in (126,306):box(x0+a*s,y,18*s,60*s,'F59B43')
text(x0,502,'FRONT',10,teal,1)
text(x0+162,502,'452 overall',10,muted,1)
text(x0+352,502,'REAR',10,teal,1)
for j,line in enumerate(['Two open notches through the 18 mm divider.','Nominal width 18 and depth 60 from the top.','Front notch extends from 126 to 144.','Rear notch extends from 306 to 324.','Both offsets start at the finished front edge.','No fitting clearance is modeled.']):
    text(445,395+20*j,line,10.7,ink,int(j==5))
box(30,519,732,68,'F4F0E9')
text(41,537,'Fit check only    /    Keep the current cutting packet separate',11,orange,1)
text(41,555,'The divider rests on the desktop. The 10 mm gap above the tower remains. No load rating has been established.',10)
text(41,572,'Verify actual thickness, end connections, bearing, anchorage and TV ventilation before cutting or installing.',10)
p.show_page();surface.finish()

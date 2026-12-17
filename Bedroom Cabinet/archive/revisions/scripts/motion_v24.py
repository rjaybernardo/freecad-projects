"""Trial motion bar envelope. Origin at the mounting face centre, axes along length, width and projection."""
import FreeCAD as App,Part
V=App.Vector
def bar(doc,group,tag,length,centre,axis,width,normal):
    created=[]
    def part(name,u,v,w,l,a,h):
        start=V(*centre)+V(*axis)*(u-length/2)+V(*width)*(v-20)+V(*normal)*w
        end=start+V(*axis)*l+V(*width)*a+V(*normal)*h
        corner=V(*(min(start[i],end[i]) for i in range(3)))
        dims=[abs(start[i]-end[i]) for i in range(3)]
        o=doc.addObject('Part::Feature','Motion_'+tag+'_'+name)
        o.Label=f'{tag} {name} • {length} mm'
        o.Shape=Part.makeBox(*dims,corner)
        group.addObject(o)
        created.append(o)
    for j,u in enumerate((20,length-60),1):part('Mount'+str(j),u,5,0,40,30,2)
    part('Body',0,0,2,length,40,13)
    part('Diffuser',32,4,15,length-40,32,2)
    part('Sensor',6,11,15,18,18,2)
    return created
def check(parts,fixed):
    for o in parts:
        assert o.Shape.isValid()
        for q in fixed:
            if q!=o and o.Shape.BoundBox.intersect(q.Shape.BoundBox):
                assert o.Shape.common(q.Shape).Volume<.01,(o.Name,q.Name)
def swept(parts,fixed,travel):
    for o in parts:
        b=o.Shape.BoundBox
        box=Part.makeBox(b.XLength+abs(travel[0]),b.YLength+abs(travel[1]),b.ZLength,
                         V(b.XMin+min(0,travel[0]),b.YMin+min(0,travel[1]),b.ZMin))
        for q in fixed:
            if q.Shape.BoundBox.intersect(box.BoundBox):assert box.common(q.Shape).Volume<.01,(o.Name,q.Name)

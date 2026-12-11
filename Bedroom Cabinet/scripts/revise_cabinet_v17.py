"""Build cabinet v17 from the saved v16 model using FreeCAD."""
import csv
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

import FreeCAD as App
import Part
from PySide6 import QtGui

import bedroom_spreadsheets
import readable_cutlists
from print_cabinet_v16_cutlist import export_letter, panel_records
from workshop_documents import DEFAULTS, nest

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models/cabinet"
SCHEDULES = ROOT / "schedules/cabinet"
WORKSHOP = ROOT / "workshop/cabinet/v17_per_sheet"
NAME = "Bedroom_Cabinet_Modern_v17"
THICKNESS = 19.6
STRIP_THICKNESS = 6
STRIP_HEIGHT = 54
GRIP_OPENING = 24
FACE_LAND = 4
STRIP_CLEARANCE = 4
RUNNER_SIDE_SPACE = 12.7
SLIDE_ADJUSTMENT = RUNNER_SIDE_SPACE - 12.5
TOL = 1e-5


def box(x, y, z, width, depth, height):
    return Part.makeBox(width, depth, height, App.Vector(x, y, z))


def update_panel(panel, obj, dims, note, bands=None):
    panel.update(object=obj.Name, finished_l=round(max(dims), 1),
                 finished_w=round(min(dims), 1), note=note)
    if bands is not None:
        panel["bands"] = bands


def revise(doc, panels):
    parts = {p["object"]: p for p in panels}
    channel_groups = [o for o in doc.Objects if o.TypeId == "App::DocumentObjectGroup"
                      and o.Name.startswith("Pull_Tower_")]
    for group in channel_groups:
        for member in group.Group:
            panels.remove(parts.pop(member.Name))
            doc.removeObject(member.Name)
        doc.removeObject(group.Name)

    doc.recompute()
    # This panel is already recessed in v16. Verify that the straight setback
    # is far enough back for the top drawer rim before retaining the panel.
    assert doc.Top002_Recessed.Shape.BoundBox.YMin >= 61.6 - TOL
    moving = {}
    next_id = 102
    for group, prefix, suffix, bottom, rim, above in (
        (doc.Centre_TV_Makeup, "Table_Drawer", "", 608.4, 696.4, 700.4),
        (doc.Drawer_Tower, "Drawer_1", "001", 103.6, 284.3, 288.3),
        (doc.Drawer_Tower, "Drawer_2", "001", 292.3, 491.1, 495.1),
        (doc.Drawer_Tower, "Drawer_3", "", 499.1, 676.8, 700.4),
    ):
        old = doc.getObject(prefix + "_Front" + suffix)
        assert old in group.Group
        key = old.Name
        f = old.Shape.BoundBox
        lip = above - GRIP_OPENING
        y_rear = THICKNESS
        bevel = [App.Vector(f.XMin - 1, FACE_LAND, lip),
                 App.Vector(f.XMin - 1, y_rear, lip - (y_rear - FACE_LAND)),
                 App.Vector(f.XMin - 1, y_rear, lip)]
        cutter = Part.Face(Part.makePolygon(bevel + bevel[:1])).extrude(App.Vector(f.XLength + 2, 0, 0))
        face = doc.addObject("Part::Feature", prefix + "_Beveled_Front")
        face.Shape = box(f.XMin, 0, f.ZMin, f.XLength, THICKNESS, lip - f.ZMin).cut(cutter).removeSplitter()
        face.Label = prefix.replace("_", " ") + " — 45° top bevel"
        face.addProperty("App::PropertyInteger", "CutListRow", "Fabrication")
        face.CutListRow = old.CutListRow
        group.addObject(face)
        if App.GuiUp:
            face.ViewObject.ShapeColor = old.ViewObject.ShapeColor
        doc.removeObject(key)
        panel = parts.pop(key)
        update_panel(panel, face, (f.XLength, lip - f.ZMin),
                     "Band all four perimeter edges. Match the top band to the 45° bevel and 4 mm flat. "
                     "Allow for 1 mm banding and check against the finished section.", [1, 1, 1, 1])
        moving[face.Name] = prefix

        def member(name):
            obj = doc.getObject(prefix + "_" + name + suffix)
            assert obj in group.Group
            moving[obj.Name] = prefix
            return obj

        left, right, back, floor = (member(k) for k in ("Side_L", "Side_R", "Back", "Bottom"))
        inner_left = left.Shape.BoundBox.XMax + SLIDE_ADJUSTMENT
        inner_width = right.Shape.BoundBox.XMin - SLIDE_ADJUSTMENT - inner_left
        for side, shift in ((left, SLIDE_ADJUSTMENT), (right, -SLIDE_ADJUSTMENT)):
            side.Placement.Base = App.Vector(side.Placement.Base.x + shift, y_rear, bottom)
            side.Height = rim - bottom
            update_panel(parts[side.Name], side, (side.Width.Value, rim - bottom), "Band the top long edge.")
        back.Placement.Base = App.Vector(inner_left, back.Placement.Base.y, bottom)
        back.Length = inner_width
        back.Height = rim - bottom
        update_panel(parts[back.Name], back, (inner_width, rim - bottom), "Band the top long edge.")
        floor.Placement.Base = App.Vector(inner_left, floor.Placement.Base.y, bottom)
        floor.Length = inner_width
        update_panel(parts[floor.Name], floor, (inner_width, floor.Width.Value), "")

        strip = doc.addObject("Part::Box", prefix + "_Grip_Strip")
        strip.Label = prefix.replace("_", " ") + " — backing strip"
        strip.Length, strip.Width, strip.Height = inner_width, STRIP_THICKNESS, STRIP_HEIGHT
        strip.Placement.Base = App.Vector(inner_left, y_rear, above - STRIP_CLEARANCE - STRIP_HEIGHT)
        strip.addProperty("App::PropertyInteger", "CutListRow", "Fabrication")
        strip.CutListRow = next_id - 1
        group.addObject(strip)
        if App.GuiUp:
            strip.ViewObject.ShapeColor = (0.70, 0.48, 0.29)
        moving[strip.Name] = prefix
        panels.append(dict(id=f"C{next_id:03d}", object=strip.Name, part=strip.Name,
                           module=panel["module"], finished_l=round(inner_width, 1),
                           finished_w=STRIP_HEIGHT, thickness=THICKNESS, bands=[1, 1, 0, 0],
                           note="Use same laminated ply. Machine back to 6 mm and band both long edges. "
                                "Keep laminate toward grip."))
        next_id += 1
    top = parts["Top002_Recessed"]
    top["note"] = "Retain v16 setback. Straight front edge begins 61.6 mm behind drawer faces."
    update_panel(top, doc.Top002_Recessed,
                 (doc.Top002_Recessed.Shape.BoundBox.XLength, doc.Top002_Recessed.Shape.BoundBox.YLength),
                 top["note"], [1, 0, 0, 0])
    doc.Bedroom_Cabinet_v16.Label = "Bedroom Cabinet v17"
    doc.Label = "Bedroom Cabinet v17"
    doc.recompute()

    excluded = set(doc.Reference_Room.OutListRecursive)
    solids = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature") and o not in excluded]
    for obj in solids:
        drawer = moving.get(obj.Name)
        if not drawer:
            continue
        assert obj.Shape.isValid() and len(obj.Shape.Solids) == 1, obj.Name
        for travel in range(0, 401, 20):
            shape = obj.Shape.copy()
            shape.translate(App.Vector(0, -travel, 0))
            for other in solids:
                if other == obj or (travel and moving.get(other.Name) == drawer):
                    continue
                if shape.BoundBox.intersect(other.Shape.BoundBox):
                    assert shape.common(other.Shape).Volume < .01, (travel, obj.Name, other.Name)


def write_csv(path, fields, rows):
    with path.open("w", newline="") as target:
        writer = csv.writer(target, lineterminator="\n")
        writer.writerow(fields)
        writer.writerows(rows)


def schedules(panels):
    counts = Counter((p["module"], p["part"], p["finished_l"], p["finished_w"], p["thickness"], p["note"])
                     for p in panels)
    cut = SCHEDULES / "cut_list_v17.csv"
    write_csv(cut, ["Module", "Part", "Qty", "Length_mm", "Width_mm", "Thickness_mm", "Edge_Work"],
              ((g, p, qty, l, w, t, note) for (g, p, l, w, t, note), qty in sorted(counts.items())))
    with (SCHEDULES / "hardware_cabinet_v16.csv").open(newline="") as source:
        reader = csv.reader(source)
        fields = next(reader)
        rows = [row for row in reader if not row[0].startswith((
            "Plywood channel", "Side-mount drawer runner", "Half-overlay", "Full-overlay"))]
    rows.extend([
        ["110° half-overlay concealed soft-close hinge and plate", 12,
         "35 mm cup. Two tall wardrobe doors × 4 plus two outer upper doors × 2. "
         "Nominal 8.1 mm overlay. Confirm plate, door weight, and left drawer clearance."],
        ["110° full-overlay concealed soft-close hinge and plate", 4,
         "35 mm cup. Two centre upper doors × 2. Nominal 18.1 mm overlay. Confirm cup setback and plate."],
        ["400 mm full-extension side-mount ball-bearing slide pair", 4,
         "One pair for the vanity drawer and three pairs for the tower. "
         "Boxes allow 12.7 mm per side. Check mounting setbacks and screw support against the actual slide."],
        ["350 mm full-extension side-mount ball-bearing slide pair", 2,
         "Candidate for two left wardrobe drawers. 381.2 mm available depth; 12.5 mm nominal side space. "
         "Hold buying/cutting until slide clearance, setback and hinge clearance are confirmed."],
    ])
    rows.append(["Drawer-front backing strip screw fixing set", 4,
                 "One per beveled drawer face. Test on an offcut and size screws for the 6 mm strip "
                 "and remaining front thickness. Keep screws below the bevel."])
    hardware = SCHEDULES / "hardware_cabinet_v17.csv"
    write_csv(hardware, fields, rows)
    return cut, hardware


def print_packet(panels, workshop=WORKSHOP, revision="v17"):
    app = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    settings = dict(DEFAULTS, AllowRotation=0)
    workshop.mkdir(parents=True, exist_ok=True)
    sheets = nest(panels, settings)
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
    assert len(rows) == len(panels) == 97
    write_csv(workshop / "CutSchedule.csv", list(rows[0]), (row.values() for row in rows))
    print(f"{len(rows)} panels nested on {len(sheets)} sheets")


def main():
    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "Bedroom_Cabinet_Modern_v16.FCStd"
        shutil.copy2(MODELS / source.name, source)
        doc = App.openDocument(str(source))
        try:
            doc.recompute()
            panels = panel_records(doc)
            revise(doc, panels)
            cut, hardware = schedules(panels)
            bedroom_spreadsheets.add(doc, str(cut), str(hardware), "Cabinet v17 — 45° vanity and tower drawer fronts")
            sheet = doc.CutList
            with cut.open(newline="") as csv_file:
                panel_lookup = {(p["module"], p["part"], p["finished_l"], p["finished_w"]): p for p in panels}
                for index, row in enumerate(csv.DictReader(csv_file), 5):
                    panel = panel_lookup[(row["Module"], row["Part"], float(row["Length_mm"]),
                                          float(row["Width_mm"]))]
                    sheet.set(f"J{index}", str(sum(panel["bands"][:2])))
                    sheet.set(f"K{index}", str(sum(panel["bands"][2:])))
            doc.recompute()
            if App.GuiUp:
                import FreeCADGui as Gui
                Gui.activeDocument().activeView().viewIsometric()
                Gui.activeDocument().activeView().fitAll()
            doc.saveAs(str(MODELS / (NAME + ".FCStd")))
        finally:
            App.closeDocument(doc.Name)
    print_packet(panels)


if __name__ == "__main__":
    main()

"""Add fitting clearance to the makeup tower in the saved v17 cabinet."""
import ast
import csv
import shutil
import tempfile
from pathlib import Path

import FreeCAD as App

import bedroom_spreadsheets
from revise_cabinet_v17 import print_packet

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models/cabinet"
SCHEDULES = ROOT / "schedules/cabinet"
OLD_WORKSHOP = ROOT / "workshop/cabinet/v17_per_sheet"
WORKSHOP = ROOT / "workshop/cabinet/v18_per_sheet"
ALLOWANCE = 10
TOL = 1e-5
JOBS = ("Drawer_1_", "Drawer_2_", "Drawer_3_")
PLINTH_NOTE = "70 mm plinth leaves a 10 mm gap below the desktop. Fit the tower upright."


def table(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def update_schedules(plinth):
    panels = []
    for row in table(OLD_WORKSHOP / "CutSchedule.csv"):
        panel = dict(id=row["id"], object=row["object"], part=row["part"], module=row["module"],
                     finished_l=float(row["finished_l"]), finished_w=float(row["finished_w"]),
                     thickness=float(row["thickness"]), bands=ast.literal_eval(row["bands"]), note=row["note"])
        if panel["object"] in plinth:
            panel["finished_w"] = plinth[panel["object"]]
            panel["note"] = f'{panel["note"]}. {PLINTH_NOTE}'
        panels.append(panel)
    panels.sort(key=lambda panel: panel["id"])
    changed = {(panel["module"], panel["part"]): panel for panel in panels if panel["object"] in plinth}
    rows = table(SCHEDULES / "cut_list_v17.csv")
    for row in rows:
        panel = changed.get((row["Module"], row["Part"]))
        if panel:
            row["Width_mm"] = panel["finished_w"]
            row["Edge_Work"] = panel["note"]
    cut = SCHEDULES / "cut_list_v18.csv"
    with cut.open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    hardware = SCHEDULES / "hardware_cabinet_v18.csv"
    shutil.copyfile(SCHEDULES / "hardware_cabinet_v17.csv", hardware)
    return panels, cut, hardware


def revise(doc):
    tower = doc.Drawer_Tower
    solids = tuple(obj for obj in tower.Group if obj.isDerivedFrom("Part::Feature"))
    plinth = [obj for obj in solids if obj.Name.startswith("Plinth_")]
    assert len(plinth) == 4
    for obj in plinth:
        obj.Height = obj.Height.Value - ALLOWANCE
    for obj in solids:
        if obj not in plinth:
            placement = obj.Placement
            placement.Base = placement.Base + App.Vector(0, 0, -ALLOWANCE)
            obj.Placement = placement
    doc.Bedroom_Cabinet_v16.Label = "Bedroom Cabinet v18"
    doc.Label = "Bedroom Cabinet v18 — tower fitting position"
    tower.addProperty("App::PropertyLength", "FittingAllowance", "Installation")
    tower.FittingAllowance = ALLOWANCE
    tower.setEditorMode("FittingAllowance", 1)
    tower.addProperty("App::PropertyString", "InstallationNote", "Installation")
    tower.InstallationNote = "Fit the tower upright. Leave the 10 mm gap open below the desktop."
    doc.recompute()

    top = max(obj.Shape.BoundBox.ZMax for obj in solids)
    desk = doc.Table_Top.Shape.BoundBox.ZMin
    assert abs(desk - top - ALLOWANCE) < TOL
    assert all(abs(obj.Height.Value - 70) < TOL for obj in plinth)
    references = set(doc.Reference_Room.OutListRecursive)
    external = [obj for obj in doc.Objects if obj.isDerivedFrom("Part::Feature")
                and obj not in solids and obj not in references]
    for obj in solids:
        drawer = next((prefix for prefix in JOBS if obj.Name.startswith(prefix)), None)
        for travel in range(0, 401, 20) if drawer else (0,):
            shape = obj.Shape.copy()
            shape.translate(App.Vector(0, -travel, 0))
            fixed = external + [o for o in solids if o != obj and
                                not (drawer and o.Name.startswith(drawer))]
            for other in fixed:
                if shape.BoundBox.intersect(other.Shape.BoundBox):
                    assert shape.common(other.Shape).Volume < .01, (obj.Name, other.Name, travel)
    return {obj.Name: obj.Height.Value for obj in plinth}


def main():
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "Bedroom_Cabinet_Modern_v17.FCStd"
        shutil.copy2(MODELS / source.name, source)
        doc = App.openDocument(str(source))
        try:
            doc.recompute()
            panels, cut, hardware = update_schedules(revise(doc))
            bedroom_spreadsheets.add(doc, str(cut), str(hardware), "Cabinet v18 — 10 mm makeup tower fitting clearance")
            sheet = doc.CutList
            lookup = {(p["module"], p["part"], p["finished_l"], p["finished_w"]): p for p in panels}
            for index, row in enumerate(table(cut), 5):
                panel = lookup[(row["Module"], row["Part"], float(row["Length_mm"]), float(row["Width_mm"]))]
                sheet.set(f"J{index}", str(sum(panel["bands"][:2])))
                sheet.set(f"K{index}", str(sum(panel["bands"][2:])))
            doc.recompute()
            doc.saveAs(str(MODELS / "Bedroom_Cabinet_Modern_v18.FCStd"))
        finally:
            App.closeDocument(doc.Name)
    print_packet(panels, workshop=WORKSHOP, revision="v18")


if __name__ == "__main__":
    main()

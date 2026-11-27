"""Print cabinet v16 sheet maps, parts and saw steps from its saved model and schedule."""
import csv
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import FreeCAD as App
from PySide6 import QtCore, QtGui, QtSvg

import readable_cutlists as print_pages
from workshop_documents import DEFAULTS, default_band, nest

PROJECT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT / "workshop/cabinet/v16_per_sheet"
MODEL = PROJECT / "models/cabinet/Bedroom_Cabinet_Modern_v16.FCStd"
CUT_LIST = PROJECT / "schedules/cabinet/cut_list_v16.csv"


def panel_records(doc):
    with CUT_LIST.open(newline="") as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        row["remaining"] = int(row["Qty"])
        row["dimensions"] = tuple(float(row[k]) for k in ("Length_mm", "Width_mm", "Thickness_mm"))
    panels = []
    objects = sorted((obj for obj in doc.Objects if "CutListRow" in obj.PropertiesList),
                     key=lambda obj: obj.CutListRow)
    for obj in objects:
        group, = [parent for parent in obj.InList if parent.TypeId == "App::DocumentObjectGroup"]
        dims = [obj.Shape.BoundBox.XLength, obj.Shape.BoundBox.YLength, obj.Shape.BoundBox.ZLength]
        dims.pop(next(i for i, d in enumerate(dims) if abs(d - 19.6) < 1e-5))
        dimensions = (*sorted((round(d, 1) for d in dims), reverse=True), 19.6)
        label = re.sub(r"Drawer_\d+_", "Drawer_", obj.Name)
        plain_name = re.sub(r"(?<=\D)\d{3}$", "", label.removesuffix("_Recessed"))
        aliases = {label, plain_name}
        if label.startswith("Door_"):
            aliases.add("Door_" + str(int(label.removeprefix("Door_"))))
        module = group.Label
        if group.Name == "Tower_Right_Shelves" and not label.startswith("Door"):
            module = group.Name
        available = [row for row in rows if row["remaining"] and row["Module"] == module
                     and row["dimensions"] == dimensions]
        row = next((row for row in available if row["Part"] in aliases), None)
        if row is None and label.startswith("Door_"):
            row = next((row for row in available if row["Part"].startswith("Door_")), None)
        if row is None and label.endswith("_Recessed"):
            row = next((row for row in rows if row["remaining"] and row["Module"] == module
                        and row["Part"] == plain_name), None)
        assert row is not None, (obj.Name, module, dimensions)
        row["remaining"] -= 1
        length, width, thickness = row["dimensions"]
        bands = default_band((module, row["Part"], length, width, thickness, row["Edge_Work"]), obj, "cabinet")
        panels.append(dict(id=f"C{obj.CutListRow + 1:03d}", object=obj.Name, part=row["Part"],
                           module=module, finished_l=length, finished_w=width, thickness=thickness,
                           bands=bands, note=row["Edge_Work"]))
    assert not any(row["remaining"] for row in rows)
    return panels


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


def main():
    app = QtGui.QGuiApplication.instance() or QtGui.QGuiApplication([])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cabinet-v16-prints-", dir=OUTPUT) as temp:
        scratch = Path(temp)
        source = scratch / MODEL.name
        shutil.copy2(MODEL, source)
        doc = App.openDocument(str(source))
        try:
            panels = panel_records(doc)
        finally:
            App.closeDocument(doc.Name)
        settings = dict(DEFAULTS, AllowRotation=0)
        sheets = nest(panels, settings)
        assert len(sheets) == 8
        assert all(not placement["rotated"] for sheet in sheets for placement in sheet["panels"])
        panel_by_id = {p["id"]: p for p in panels}
        pdfs = []
        table_rows = []
        original_start = print_pages.start

        def start(title, subtitle, footer):
            return original_start(title, subtitle, "Letter landscape | Actual size | Cabinet v16 | L parallel to sheet length / grain")

        print_pages.start = start
        for index, sheet in enumerate(sheets, 1):
            paths = print_pages.sheet_pack(scratch, index, sheet, panels, settings, len(sheets), "Cabinet v16")
            pdf = OUTPUT / f"Sheet_{index:02d}.pdf"
            export_letter(paths, pdf)
            pdfs.append(pdf)
            for number, placement in enumerate(sheet["panels"], 1):
                panel = panel_by_id[placement["id"]]
                table_rows.append(dict(Sheet=index, Number=number, Grain="L along sheet length",
                                       Rotated=placement["rotated"], **panel))
        combined = OUTPUT / "Cabinet_v16_Cut_List_Per_Plywood_Sheet.pdf"
        if combined.exists():
            combined = scratch / combined.name
        subprocess.run(["pdfunite", *map(str, pdfs), str(combined)], check=True)
        if combined.parent == scratch:
            combined.replace(OUTPUT / combined.name)
    with (OUTPUT / "CutSchedule.csv").open("w", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(table_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table_rows)
    assert len(table_rows) == 101
    print(f"{len(table_rows)} panels on {len(sheets)} sheets")


if __name__ == "__main__":
    main()

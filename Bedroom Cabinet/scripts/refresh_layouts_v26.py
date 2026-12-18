"""Run via freecadcmd to regenerate only v26 saw layouts from the saved schedules."""
import csv,sys,runpy
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from layout_v26 import print_packet
s=root/'schedules/cabinet'
w=root/'workshop/cabinet/v26'
def rows(name):
    with (s/name).open() as f:
        return list(csv.DictReader(f))
full=rows('cut_list_v26.csv')
centre=rows('cut_list_makeup_v26.csv')
remaining=[r for r in full if r not in centre]
assert len(centre)==48 and len(remaining)==56 and len(full)==104
for label,parts in [('Makeup',centre),('Remaining',remaining)]:
    panels=[dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],
                 finished_l=float(r['Length_mm']),finished_w=float(r['Width_mm']),thickness=float(r['Thickness_mm']),
                 bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))) for r in parts]
    print_packet(panels,w/label,'v26_'+label)

# The combined purchase always uses Plan B, independent of the two staged purchases.
runpy.run_path(str(root/'scripts/half_sheet_v26.py'))

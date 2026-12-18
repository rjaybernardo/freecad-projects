"""Run via freecadcmd to regenerate only v25 saw layouts from the saved schedules."""
import csv,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from layout_v25 import print_packet
s=root/'schedules/cabinet'
w=root/'workshop/cabinet/v25'
def rows(name):
    with (s/name).open() as f:
        return list(csv.DictReader(f))
full=rows('cut_list_v25.csv')
centre=rows('cut_list_makeup_v25.csv')
remaining=[r for r in full if r not in centre]
assert len(centre)==50 and len(remaining)==56 and len(full)==106
for label,parts in [('Makeup',centre),('Remaining',remaining),('Full',full)]:
    panels=[dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],
                 finished_l=float(r['Length_mm']),finished_w=float(r['Width_mm']),thickness=float(r['Thickness_mm']),
                 bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))) for r in parts]
    print_packet(panels,w/label,'v25_'+label)

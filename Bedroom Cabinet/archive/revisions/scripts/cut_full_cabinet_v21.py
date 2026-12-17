"""Nest all v21 Woodtek pieces from the saved schedule using freecadcmd."""
from pathlib import Path
import runpy
m=runpy.run_path(str(Path(__file__).with_name('revise_cabinet_v21.py')))
rows=m['read'](m['s']/'cut_list_v21.csv')
parts=[dict(id=r['ID'],object=r['Object'],part=r['Part'],module=r['Module'],note=r['Note'],
            finished_l=float(r['Length_mm']),finished_w=float(r['Width_mm']),thickness=18,
            bands=list(map(int,r['Bands_L1_L2_W1_W2'].split()))) for r in rows if r['Thickness_mm']=='18']
assert len(parts)==124
folder=m['w']/'Full_Build'
m['print_packet'](parts,workshop=folder,revision='v21_full')
m['write'](folder/'ACP.csv',[r for r in rows if r['Thickness_mm']=='3'])
import subprocess
subprocess.run(['pdfunite',*[m['w']/(f+'.pdf') for f in ('Drawer_Bottoms','TV_Reinforcement','Drawer_Grip_Section','Hardware')],folder/'Cabinet_v21_full_Cut_List_Per_Plywood_Sheet.pdf',folder/'Full_Build.pdf'],check=True)

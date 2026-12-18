"""Keep the Plan B page numbers identical in the cut list and workshop packet."""
import shutil
import subprocess
import tempfile
from pathlib import Path


def assemble(workshop):
    full = workshop / 'Full'
    maps = [full / f'Sheet_{n:02d}.pdf' for n in range(1, 9)]
    sections = ('Frame', 'Drawer_Bottoms', 'Drawer_Grip_Section', 'TV_Reinforcement',
                'Hardware', 'LED_Order', 'Motion_Fit')
    with tempfile.TemporaryDirectory() as directory:
        tmp = Path(directory)
        cuts = tmp / 'Plan_B.pdf'
        packet = tmp / 'Full.pdf'
        subprocess.run(['pdfunite', full/'Index.pdf', *maps, workshop/'Divider_Joint.pdf', cuts], check=True)
        subprocess.run(['pdfunite', cuts, *(workshop/f'{key}.pdf' for key in sections), packet], check=True)
        for target in (workshop/'Plan_B.pdf', workshop/'Full_Cut_Sheets.pdf',
                       full/'Cabinet_v26_Full_Cut_List_Per_Plywood_Sheet.pdf'):
            shutil.copyfile(cuts, target)
        shutil.copyfile(packet, workshop/'Full.pdf')

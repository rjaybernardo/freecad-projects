"""Build the default full v26 print packet with freecadcmd. No model edits."""
import csv
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'scripts'))
import layout_v26 as layout
import readable_cutlists as draw

workshop = root / 'workshop/cabinet/v26'
with (root / 'schedules/cabinet/cut_list_v26.csv').open() as source:
    rows = list(csv.DictReader(source))
parts = {}
for row in rows:
    assert float(row['Thickness_mm']) == 18 and int(row['Qty']) == 1
    parts[row['ID']] = dict(
        id=row['ID'], object=row['Object'], part=row['Part'], module=row['Module'], note=row['Note'],
        finished_l=float(row['Length_mm']), finished_w=float(row['Width_mm']), thickness=18.,
        blank_l=float(row['Blank_L']), blank_w=float(row['Blank_W']),
        bands=list(map(int, row['Bands_L1_L2_W1_W2'].split())))

# Fixed-grain guillotine search result. Each line is a sheet. Each token
# identifies a blank, its stock origin in tenths of a mm and its first cut axis.
plan = """
C038:50,50,Y C005:50,6582,Y C093:50,10944,Y R01:50,11076,Y M02:50,11698,Y C043:20082,6582,X M04:4108,11698,X M01:8166,11698,Y M03:15584,11698,Y C061:20082,7484,Y C014:20082,9494,X
C037:50,50,Y C029:50,6582,Y C092:50,10944,Y R02:50,11076,Y C010:20082,6582,Y C104:50,11698,Y C048:20082,10154,X C102:4108,11698,X C105:11526,11698,X
C028:50,50,Y C009:50,4412,Y C023:50,8344,Y C007:19782,8344,X C090:20082,4412,Y C015:20882,50,X C024:20082,7444,Y C020:20882,1372,X
C006:50,50,Y C032:50,4412,Y C036:50,8344,Y C030:19782,8344,X C026:20882,50,X C035:20082,4412,X C049:20882,882,Y C003:20882,1614,X C004:20882,2446,X C027:20882,3278,X
C081:50,50,X C054:12722,50,X C084:17704,50,X C053:12722,1890,X C051:17704,3032,Y C085:17704,7394,Y C078:12722,5802,X C073:12722,8834,Y C033:50,4412,Y C074:4212,4412,Y C034:8334,4412,Y C047:17704,10376,X C080:50,7984,Y C046:17704,11108,Y
C040:50,50,Y C059:13082,50,X C069:18064,50,X C039:50,4592,Y C083:50,9134,X D01:4412,9134,X C070:13082,4592,Y C041:4412,9956,X C019:4412,10748,Y C013:8264,10748,Y C071:17934,4592,Y C091:12444,9134,Y C077:16226,9134,Y C056:20008,9134,X C064:13082,1890,Y C042:20008,10963,X C018:13082,7614,X C001:13082,3715,Y C017:16934,7614,Y C012:20446,7614,X
C082:50,50,Y C089:50,3082,X C008:50,6654,X C031:4412,3082,X C045:8774,3082,Y C079:13082,50,X C087:4412,6654,Y C055:50,10226,X C058:16192,3082,X C063:20250,3082,X C075:8774,6754,X C065:8774,10326,X C044:13136,6754,Y C103:4412,9686,X C086:17444,50,Y C062:4412,10128,Y C050:13136,7656,X C052:19372,7656,Y
C076:50,50,Y C011:50,3082,Y C072:3982,50,X C068:50,6654,X C022:4212,3082,X C088:4108,6654,X C060:8230,6654,Y C066:8230,8664,Y C067:50,10326,X C021:8344,50,Y C002:8230,10463,X C057:4108,10226,X C025:8230,11295,X C016:8374,3082,Y
""".strip().splitlines()


def make_sheet(number, instructions):
    origins = {}
    for token in instructions.split():
        key, location = token.split(':')
        x, y, axis = location.split(',')
        origins[int(x), int(y)] = (key, axis)
    sheet = dict(panels=[], cuts=[])

    def cut(region, axis, size, key):
        j = 'XY'.index(axis)
        if size == region[2+j]:
            return region, None
        assert 0 < size <= region[2+j] - 32, (key, region, axis, size)
        sheet['cuts'].append(dict(axis=axis, from_edge=size/10, at=(region[j]+size)/10,
                                  span=region[3-j]/10, kerf=3.2, panel=key, region=[v/10 for v in region]))
        left, right = region.copy(), region.copy()
        left[2+j] = size
        right[j] += size+32
        right[2+j] -= size+32
        return left, right

    def process(region):
        if region is None or tuple(region[:2]) not in origins:
            return
        x, y = region[:2]
        key, first = origins.pop((x, y))
        p = parts[key]
        sizes = dict(X=round(p['blank_l']*10), Y=round(p['blank_w']*10))
        second = 'Y' if first == 'X' else 'X'
        strip, rest = cut(region, first, sizes[first], key)
        blank, end = cut(strip, second, sizes[second], key)
        sheet['panels'].append(dict(id=key, x=x/10, y=y/10, l=blank[2]/10, w=blank[3]/10, rotated=False))
        # Finish the short end of each strip before starting a new strip.
        process(end)
        process(rest)

    region = [50, 50, 24300, 12100]
    if number == 8:
        region, _ = cut(region, 'X', 12000, 'SPLIT')
    process(region)
    assert not origins
    remnants = layout.validate(sheet, parts)
    if number == 8:
        assert (1208.2, 5., 1226.8, 1210.) in remnants
        # A 1220-square sheet has 1210 along the grain after trimming.
        # Only the first parent length and the saved offcut change.
        assert sheet['cuts'][0]['from_edge'] == 1200
        assert all(step['region'][0]+step['region'][2] <= 1205.001 for step in sheet['cuts'][1:])
        assert 12100 - 12000 - 32 == 68
    area = sum(p['l']*p['w'] for p in sheet['panels']) + sum(b[2]*b[3] for b in remnants)
    assert abs(area + sum(c['span']*3.2 for c in sheet['cuts']) - 2430*1210) < .001
    return sheet


sheets = [make_sheet(i, line) for i, line in enumerate(plan, 1)]
assert len(sheets) == 8 and len(parts) == len(rows) == 104
assert sorted(p['id'] for s in sheets for p in s['panels']) == sorted(parts)
assert sum(len(s['cuts']) for s in sheets) == 171
for index, key in [(1, 'R01'), (2, 'R02'), (6, 'C069')]:
    assert key in [p['id'] for p in sheets[index-1]['panels']]

# Bound the spare area in seven sheets by adding half a kerf to each
# rectangle on all four sides, including the trimmed sheet perimeter.
sizes = [(round(p['blank_l']*10)+32, round(p['blank_w']*10)+32) for p in parts.values()]
spare = 7*24332*12132 - sum(a*b for a,b in sizes)
assert sizes.count((20832, 6532)) == 2
assert min(a for a,b in sizes)*2 > 3500
gap = 3500 - max(a for a,b in sizes if a <= 3500)
assert 0 < spare < 2*6532*gap
print('Seven sheets, available vs unavoidable space in mm²', spare/100, 2*6532*gap/100)


def index_page(path):
    svg = draw.start('FULL MAKEUP CABINET   /   V26   •   PLAN B',
                     '104 blanks   |   7 full sheets plus a half or full sheet   |   171 saw steps after trim   |   All dimensions in mm',
                     'Plan B only   /   L follows the face grain. Use the blank sizes shown. All edge allowances are included.')
    def line(x, y, text, size=4.3, bold=False):
        draw.label(svg, x, y, text, size, font_weight='bold' if bold else 'normal')
    svg.append('<rect x="10" y="32" width="277" height="21" fill="#fff0d9"/>')
    line(14, 40, 'Use uncut stock. Sheet 8 can be a matching 1220 x 1220 half sheet.', 4.8, True)
    line(14, 48, 'Use Plan B for all eight maps. Test the 3.2 mm kerf before cutting. Start on page 2.')
    line(10, 65, 'Sheet index', 5.2, True)
    line(148, 65, 'Sheet 8   /   Full sheet option', 5.2, True)
    for x, text in zip([10, 37, 62, 87, 111], ['Sheet', 'Page', 'Parts', 'Cuts', 'Yield']):
        line(x, 76, text, bold=True)
    page = 2
    for i, sheet in enumerate(sheets, 1):
        n, k = len(sheet['panels']), len(sheet['cuts'])
        area = sum(p['l']*p['w'] for p in sheet['panels'])
        y = 77 + i*9
        if i % 2:
            svg.append(f'<rect x="10" y="{y-6}" width="125" height="8.8" fill="#eaf1f4"/>')
        for x, value in zip([11, 38, 63, 88, 111], [f'{i:02}', page, n, k, f'{100*area/(2440*1220):.1f}%']):
            line(x, y, value)
        page += 1 + math.ceil(n/11) + math.ceil(k/16)
    line(10, 159, f'Divider C069   /   Joint drawing on page {page}', bold=True)
    svg.append('<rect x="148" y="73" width="66" height="67" fill="#dce8ef"/>')
    svg.append('<rect x="214.5" y="73" width="67.5" height="67" fill="#bce6d5"/>')
    for x, action, size in [(181,'CUT PARTS','1200 x 1210'), (248,'KEEP','1226.8 x 1210')]:
        draw.label(svg, x, 104, action, 5, text_anchor='middle', font_weight='bold')
        draw.label(svg, x, 113, size, 4.5, text_anchor='middle')
    line(148, 149, 'Measure 1200 from the trimmed left edge.')
    line(148, 157, 'Keep the right side if using a full sheet.')
    line(10, 172, 'Full stock 2440 x 1220. Plyboard 18 total including both laminated faces. Trim 5 per edge. Band 1 where marked.')
    line(10, 181, 'Check the kerf on a test cut. Recheck this layout if it differs. Core and face thicknesses are unmeasured.')
    line(10, 190, 'Yield uses full sheet area. Overall yield is 85.4% with eight full sheets or 91.1% with a half sheet for sheet 8.')
    return draw.save(svg, path)


original_pack = draw.sheet_pack


def marked_pack(folder, number, *args):
    pages = original_pack(folder, number, *args)
    if number == 8:
        scale = min(277/2440, 138/1220)
        x, y = 10+1208.2*scale, 44+5*scale
        width, height = 1226.8*scale, 1210*scale
        svg = [pages[0].read_text().split('</svg>')[0],
               f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="#bce6d5"/>']
        for h, text in [(103, 'FULL SHEET ONLY   /   KEEP'), (114, '1226.8 x 1210 mm')]:
            draw.label(svg, x+width/2, h, text, 5, text_anchor='middle', font_weight='bold')
        draw.save(svg, pages[0])
        for page in pages:
            page.write_text(page.read_text().replace(
                'Stock 2440 x 1220 mm | kerf 3.2 mm | trim 5 mm each edge',
                'Full sheet shown. A matching 1220 x 1220 half sheet also works. Keep the grain along X.').replace(
                'Numbers match the following parts table. Orange = edge band. Use table dimensions.',
                'On half stock, trim 5 per edge and cut at 1200. Only 6.8 remains on the right. Orange = edge band.').replace(
                'Use sheet positions only for matching kerf. For narrower cuts use From edge. For wider cuts recheck layout.',
                'Half sheet option only | Step 1 starts at 1210 x 1210 after trim. Keep the 1200 side. The right strip is 6.8.'))
    for page in pages:
        page.write_text(page.read_text().replace(
            'Use sheet positions only for matching kerf. For narrower cuts use From edge. For wider cuts recheck layout.',
            'Measure from the current edge. If the kerf differs from 3.2 mm, check the layout before cutting.'))
    return pages


with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory)
    app = layout.QtGui.QGuiApplication.instance() or layout.QtGui.QGuiApplication([])
    draw.sheet_pack = marked_pack
    try:
        layout.print_packet(list(parts.values()), tmp, 'v26 Plan B', sheets)
    finally:
        draw.sheet_pack = original_pack
    layout.export_letter([index_page(tmp/'index.svg')], tmp/'index.pdf')
    full_dir = workshop/'Full'
    full_dir.mkdir(exist_ok=True)
    for file in [tmp/'CutSchedule.csv', tmp/'Layout.json', *sorted(tmp.glob('Sheet_*.pdf'))]:
        shutil.copyfile(file, full_dir/file.name)
    shutil.copyfile(tmp/'index.pdf', full_dir/'Index.pdf')
    from plan_b_packet import assemble
    assemble(workshop)
    print('Plan B complete')

# Full makeup cabinet v26 · Plan B

**[Print Plan B · 36 pages](Plan_B.pdf)** · [Sheet 1](Full/Sheet_01.pdf) · [Workshop packet · 43 pages](Full.pdf)

**Plan B is the default for the full cabinet.** All 104 parts fit on seven 2440 × 1220 mm sheets plus one matching 1220 × 1220 mm half sheet. If using eight full sheets, keep the 1226.8 × 1210 mm offcut from sheet 8.

| Sheet | Parts | Cuts | Start page | Sheet | Parts | Cuts | Start page |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| [Sheet 01](Full/Sheet_01.pdf) | 11 | 17 | 2 | [Sheet 05](Full/Sheet_05.pdf) | 14 | 22 | 15 |
| [Sheet 02](Full/Sheet_02.pdf) | 9 | 16 | 6 | [Sheet 06](Full/Sheet_06.pdf) | 20 | 33 | 20 |
| [Sheet 03](Full/Sheet_03.pdf) | 8 | 15 | 9 | [Sheet 07](Full/Sheet_07.pdf) | 18 | 29 | 26 |
| [Sheet 04](Full/Sheet_04.pdf) | 10 | 16 | 12 | [Sheet 08](Full/Sheet_08.pdf) | 14 | 23 | 31 |

**Before cutting**, check that the plyboard measures 18 mm including both laminated faces. The core and individual laminate thicknesses are unmeasured. Test the 3.2 mm kerf and check the 1 mm edge band. Recheck the layout if either differs. Trim 5 mm from each edge. Cut the blank dimensions with L along the face grain. The bed’s plywood scraps are excluded.

**Sheet 8** starts on page 31. With either stock size, measure 1200 mm along the grain from the trimmed left edge. Use the left 1200 × 1210 mm section for the 14 blanks. A half sheet leaves a 6.8 mm strip on the right. The large green area on the map applies only to a full sheet.

**TV parts** · R01 is item 7 on sheet 1, R02 is item 6 on sheet 2 and C069 is item 5 on sheet 6. Check the joint on page 36 before notching the divider.

[Divider joint](Divider_Joint.pdf) · [Hardware](Hardware.pdf) · [Start Here](../../../START_HERE.md)

The [centre](Makeup.pdf) and [remaining units](Remaining.pdf) are separate purchasing options. Plan B already includes both groups.

## Reproduction

Run `freecadcmd scripts/refresh_layouts_v26.py` to refresh the two separate layouts and Plan B from the saved schedules. To refresh only the full cabinet, use `freecadcmd scripts/half_sheet_v26.py`. Both keep the saved models unchanged.

For updated drawings, run `python scripts/tv_support_sheet_v26.py` and `python scripts/cabinet_v26_workshop.py`. The latter assembles the workshop packet with Plan B first. Check the saved models and layouts with `freecadcmd scripts/validate_v26.py`.

The [original layout and scripts](../../../archive/v26-original/README.md) are retained for reference.

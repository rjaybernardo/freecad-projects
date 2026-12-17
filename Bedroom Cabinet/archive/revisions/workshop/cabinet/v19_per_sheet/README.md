# Cabinet v19 • Workshop

[Print the 37-page packet](Cabinet_v19_Workshop.pdf) · [All 131 pieces](../../../schedules/cabinet/cut_list_v19.csv) · [Hardware](../../../schedules/cabinet/hardware_cabinet_v19.csv) · [Saved model](../../../models/cabinet/Bedroom_Cabinet_Modern_v19.FCStd)

Use Letter landscape. Sizes are in mm. The wardrobe is complete. Check existing boxes before any retrofit and filter out completed modules when buying stock. The seven-sheet plan covers the **whole case design**. It is not an estimate of what remains to buy.

## Before cutting

- Measure core, laminate per face, finished thickness and band. Case and grips retain the v18 assumption of 18 + 0.8 + 0.8 = 19.6. Woodtek scraps are modeled as 18 finished. An 18 finished case requires resizing. Do not apply the 19.6 layout to it.
- [Seven case layouts](Cabinet_v19_Cut_List_Per_Plywood_Sheet.pdf) and [placements](CutSchedule.csv) cover 96 panels. Stock is 2440 × 1220 with 5 trim per edge, 4 kerf, 1 band, long direction fixed. Use blank sizes for sawing. Band flags follow the two long edges then the two ends. Verify orientation against actual exposed edges.
- [Offcut list](Offcut_List.pdf) and [individual labels](Offcuts.csv) cover 29 Woodtek pieces and six ACP panels. Measure scraps after cleaning the edges. Allow actual kerf. No offcut yield assumed.
- [Hardware checks](Hardware.pdf) include provisional slide lengths. Check manufacturer drawings, mounting faces and screw locations. A 400 slide against a 380.4 side needs explicit fixing and setback checks. The 47.6 vanity side must clear the runner. Verify cabinet-side mounting support in the actual opening.

## Fit sequence

1. [Drawer sections](Drawer_Bottoms.pdf) — fit 20 wide perimeter strips flat in every box. S01 fits between the front and rear strips beneath one continuous vanity bottom. Dry-fit one panel with 0.5 trial clearance per edge. Check mechanical retention, deburring, loaded deflection, slide travel and box squareness. The three trial widths are 285.6, 734.4 and 395.2 for wardrobe, vanity and tower. Depth is 359.8. Clear vanity height to the box side is 26.6.
2. [Grip sections and tower elevations](Drawer_Grip_Section.pdf) — fixed plywood L under each top and C between stacked makeup drawers. Keep outside sides solid and door cabinets intact. Keep the 70 plinth on the floor and 10 gap open above the tower. Confirm finger access and the independent desktop load path. Original bevel drawings are historical.
3. [TV ledge](TV_Reinforcement.pdf) — fit the four 60 high ribs upright under C039 and verify end connections, bearing and divider support. Orange in the views marks reinforcement and blue marks ACP. Inspect LED routing, actual profile, driver access and the remaining shelf section before machining.
4. [Samsung QA55QE1DAGXXP](https://www.samsung.com/ph/tvs/qled-tv/qe1d-55-inch-qled-4k-tizen-os-smart-tv-qa55qe1dagxxp/) uses its two factory feet. Verify actual pad locations, weight and [manufacturer clearances](https://www.samsung.com/ph/support/model/QA55QE1DAGXXP/) before installation. The nominal 33.95 side and 32.2 overhead gaps are tight. Confirm cabinet anchorage and TV restraint separately. Geometry checks do not establish load capacity.

## Reproduction

Run `freecadcmd scripts/revise_cabinet_v19.py` from the project root, then `python scripts/cabinet_v19_workshop.py` with pycairo and pdfunite. The FreeCAD script works from a temporary v18 copy. Use `scripts/capture_cabinet_v19.FCMacro` for disposable GUI captures. To inspect the design, open the saved model directly.

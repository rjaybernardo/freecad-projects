# Cabinet v22 • Workshop

**Start from scratch** with the [46-page full build](Full_Build/Full_Build.pdf), [124 wood labels](Full_Build/CutSchedule.csv) and [six ACP panels](Full_Build/ACP.csv). All wood supports are already on the eight sheets. The older 95-panel layout and makeup-only plan below are alternatives. Do not combine them. The first page gives the mirror lighting layout.

[Print the 40-page packet](Cabinet_v22_Workshop.pdf) · [All 130 pieces](../../../schedules/cabinet/cut_list_v22.csv) · [Hardware](../../../schedules/cabinet/hardware_cabinet_v22.csv) · [Saved model](../../../models/cabinet/Bedroom_Cabinet_Modern_v22.FCStd)

**For the makeup build** use [three sheets for the makeup cabinet](Makeup_Only.pdf) and [60 labels](Makeup_Only.csv). Includes the TV and makeup centre, both back panels, drawer tower, all four TV ribs and all 17 wood drawer supports for those four drawers. Excludes upper cabinets, wardrobe, scribes and ACP. Use existing sound offcuts first. Do not add this batch to the whole-cabinet plan or cut duplicate support pieces.

Use Letter landscape. Sizes are in mm. The bed cabinet is complete. The separate wardrobe, TV and makeup cabinet is unstarted.

## Before cutting

- One wood stock throughout, [Woodtek laminated Falcata](https://autodiscover.citihardware.com/products/plyboard-woodtek-pwo0623-yjl-1-18x1220x2440mm-1080100947985), modeled as 18 mm total including both faces. Measure the finished sheet, core, laminate and edge band. Individual layer thicknesses are unknown. If actual finished thickness differs, resize mating parts first.
- [Eight case layouts](Cabinet_v22_Cut_List_Per_Plywood_Sheet.pdf) and [placements](CutSchedule.csv) cover 95 panels. Stock is 2440 × 1220 with 5 trim per edge, 4 kerf, 1 band, long direction fixed. Use blank sizes for sawing. Band flags follow the two long edges then the two ends. Verify orientation against actual exposed edges.
- [Offcut list](Offcut_List.pdf) and [individual labels](Offcuts.csv) cover 29 Woodtek pieces and six ACP panels. Measure scraps after cleaning the edges. Allow actual kerf. No offcut yield assumed.
- [Hardware checks](Hardware.pdf) include provisional slide lengths. Check manufacturer drawings, mounting faces and screw locations. A 400 slide against a 382 side needs explicit fixing and setback checks. The 88 vanity side must clear the runner. Verify cabinet-side mounting support in the actual opening.

[Order sheet](LED_Order.pdf) · [Lighting checklist](LED_Order.csv)

## Cabinet v22 lighting

**Leave the TV ledge C039 solid.** Do not route a light into the ledge, divider or mirror-bay sides. Use four front-facing diffused bars around the 680 × 450 glass. Fit to the back panels with 2 mm around the mirror. A trial 16 × 8 mm surface profile gives an outside frame of 716 × 486 mm and 14 mm clearance above. Fit the two 454 mm uprights between the two 716 mm rails. Confirm the diffuser and cap details before cutting. Keep clips clear of the joint between the backs.

| Candidate order | Qty | Confirm before checkout |
|---|---:|---|
| Mirror, constant light, four cuttable 80 cm branches | 1 kit | One manual switch, no motion timer, neutral 4000 K and CRI ≥90 preferred. Four leads must reach the corners. |
| Wardrobes, one cuttable 1 m door kit per side | 2 kits | Independent door-open ON and closed OFF, 900 mm runs. The seller screenshots do not establish this option. |
| Mirror aluminum profile with opal cover | 3 × 1 m | Only if absent from kit. Check strip, connector exit and cover against the trial 12 × 5 mm internal space. |
| Wardrobe profile with cover | 2 × 1 m | Only if absent. Check the separate 10 × 6 mm outer envelope and actual internal width. |

The 80 cm option appears in the supplied screenshot. The displayed ₱263 is for 60 cm warm light. Confirm the 80 cm quote. Strip cuts must follow actual marks. Trial targets are 700 and 450 mm only if the kit permits those cuts and the cable exits fit. Leave corner space for end connections. Check the manufacturer's dimensional drawings before buying profiles.

**Routing proposal.** Run the mirror leads along the outside of the frame in a removable cover toward the right shelves. Check actual connector dimensions, bend space and lead reach before making any pass-through. Keep each wardrobe sensor independent and check door alignment and hinge sweep. Test the mirror with both doors shut. Reserve ventilated, accessible space for compatible supplied adapters, with each control reachable. Verify input rating, output voltage, total load and plug type against the kit labels. No driver, wire route or holes have been finalized.

**Ask the seller** — 常亮款四层每层80厘米，能否四条同时手动开关？有4000K、显色指数Ra≥90的吗？请提供灯带宽度、厚度、可裁剪间距、接头尺寸、每条引线长度和电源铭牌照片。另需两套独立门控灯，每套一米，开门亮、关门灭，可裁到90厘米吗？是否包含铝槽、扩散罩、门控开关和电源？

## Fit sequence

1. [Drawer sections](Drawer_Bottoms.pdf) — fit 20 wide perimeter strips flat in every box. S01 fits between the front and rear strips beneath one continuous vanity bottom. Dry-fit one panel with 0.5 trial clearance per edge. Check mechanical retention, deburring, loaded deflection, slide travel and box squareness. The three trial widths are 292, 737.6 and 401.6 for wardrobe, vanity and tower. Depth is 363. Clear vanity height to the box side is 67.
2. [Grip sections and tower elevations](Drawer_Grip_Section.pdf) — use a moving L at each square front. Match C102–C105 to M01–M04. The pocket takes 42 mm at the front of each box. Clear heights behind it are 67 mm for the vanity and 159.7, 177.8 and 156.7 mm bottom to top. Check the 24 mm finger pocket on a sample. Keep outside sides solid and door cabinets intact. Keep the 70 plinth on the floor and 10 gap open above the tower. Confirm finger access and the independent desktop load path. The fixed v19 grips and original bevel drawings are historical.
3. [TV ledge](TV_Reinforcement.pdf) — fit the four 60 high ribs upright under C039 and verify end connections, bearing and divider support. Orange in the views marks reinforcement and blue marks ACP. Leave C039 at full thickness. No TV light or LED recess.
4. [Samsung QA55QE1DAGXXP](https://www.samsung.com/ph/tvs/qled-tv/qe1d-55-inch-qled-4k-tizen-os-smart-tv-qa55qe1dagxxp/) uses its two factory feet. Verify actual pad locations, weight and [manufacturer clearances](https://www.samsung.com/ph/support/model/QA55QE1DAGXXP/) before installation. The nominal 33.95 side and 32.2 overhead gaps are tight. Confirm cabinet anchorage and TV restraint separately. Geometry checks do not establish load capacity.

## Reproduction

Run `freecadcmd scripts/revise_cabinet_v22.py` from the project root, then `python scripts/cabinet_v22_workshop.py` with pycairo and pdfunite. The FreeCAD script works from a temporary v21 copy. Use `scripts/capture_cabinet_v22.FCMacro` for disposable GUI captures. To inspect the design, open the saved model directly.

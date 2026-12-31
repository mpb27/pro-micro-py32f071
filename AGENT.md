# AGENT.md

Conventions, BOM decisions, part-selection rationale, and release procedures for `pro-micro-py32f071`.

## Project Layout
- Active KiCad project: `kicad/v1/pro-micro-py32f071-v1.kicad_pro`
- Schematic: `kicad/v1/pro-micro-py32f071-v1.kicad_sch`
- PCB: `kicad/v1/pro-micro-py32f071-v1.kicad_pcb` (4-layer: `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`)
- Working BOM export: `kicad/v1/output/bom.csv`
- Release artifacts: `release/v1/`
- Reference datasheets & specs: `references/`

## Schematic Field Conventions
- Custom fields added to all BOM components (all **hidden** on the schematic canvas):
  - `LCSC`
  - `Manufacturer`
  - `MPN`
- `Description`: Digi-Key style, **ALL CAPS**, including component technology (e.g., `RES 1K OHM 1% 1/16W 0402 THICK FILM`, `CAP CER 0.1UF 16V 10% X7R 0402 MLCC`).
- `Datasheet`:
  - Keep existing part-specific manufacturer datasheet URLs (`U3` keeps `cj-elec.com` URL).
  - For generic-`Value` parts (resistors, capacitors, pin headers) and parts whose ordering code/datasheet was updated (`J4`, `J5`, `D2`), use `https://www.lcsc.com/datasheet/<LCSC>.pdf`.
- `Value` and `Footprint`: Keep existing values/footprints unless a specific part substitution is made (`D2` updated to `TPSP0502BAJTG`).
- Graphic symbols (`LOGO1`, `LOGO2`): Leave untouched; keep `in_bom no` so they are excluded from BOM exports.

## BOM & Part Selection Decisions
- **JLCPCB assembly preference:** Prefer **Basic** or **Preferred Extended** parts for resistors and capacitors.
  - **0.1 µF 0402 (`C1`, `C4–C6`):** `C1525` (`CL05B104KO5NNNC`, Samsung Electro-Mechanics, 16 V X7R ±10%, **Basic**).
  - **1 µF 0402 (`C7`):** `C52923` (`CL05A105KA5NQNC`, Samsung Electro-Mechanics, 25 V X5R ±10%, **Basic**).
  - **10 µF 0805 (`C2`):** `C15850` (`CL21A106KAYNNNE`, Samsung Electro-Mechanics, 25 V X5R ±10%, **Basic**).
  - **10 pF 0402 (`C10`, `C11`):** `C32949` (`CL05C100JB5NNNC`, Samsung Electro-Mechanics, 50 V C0G/NP0 ±5%, **Basic**).
  - **1 kΩ (`R5`, `R9`, `R10`) / 5.1 kΩ (`R3`, `R4`, `R8`) 0402:** UNI-ROYAL `C11702` (`0402WGF1001TCE`) and `C25905` (`0402WGF5101TCE`), both **Basic**.
  - **51 Ω 0402 (`R1`, `R2`):** UNI-ROYAL `C25125` (`0402WGF510JTCE`, **Preferred Extended**) — replaced 68 Ω (`C25131`, Extended) to eliminate a $3 fee.
  - **330 Ω 0402 (`R11`):** UNI-ROYAL `C25104` (`0402WGF3300TCE`, **Basic**).
  - **33 kΩ (`R7`, top) / 22 kΩ (`R6`, bottom) 0402:** UNI-ROYAL `C25779` (`0402WGF3302TCE`) and `C25768` (`0402WGF2202TCE`), both **Basic** — sets `CJ432E` to `3.110 V` at `56.5 µA` divider current.
- **Exact MPN parts:** Keep schematic MPNs verbatim when available; flag sourcing issues instead of silently substituting.
  - **`U1` (`PY32F071C1BT6`):** Not present in LCSC/jlcsearch catalog; `LCSC` left blank (QFN-48 variant `PY32F071C1BU6TR` exists on LCSC). Still included in the JLCPCB BOM/CPL with blank LCSC for review.
- **Pin headers (`J1`/`J3` 1×12, `J2` 1×05):**
  - Marked **DNP** (unpopulated, Pro Micro style).
  - Assigned standard 2.54 mm vertical male unshrouded reference headers with 6 mm mating post (`XFCN` `PZ254V-11-12P` / `C2840012` and `PZ254V-11-05P` / `C492404`).
- **USB ESD diodes (`D2`, `D4`):** Replaced single SOT-323 `TPSP0502BAJTG` (`C19829474`, Extended) with two unidirectional **`H5VU10U`** DFN1006-2L (`Diode_SMD:D_SOD-882`) diodes (`C22395519`, R+O, **Preferred Extended**, 0.8 pF, 5 V `Vrwm`, 16 V clamp).
- **USB clamping diode (`D1`):** Replaced `BAV70W` (`C68980`, Extended) with **`BAT54CW`** (`C22392482`, R+O, **Preferred Extended**, SOT-323 dual common-cathode Schottky) to clip USB D+/D− near 3.4 V with the 3.11 V shunt.
- **Shunt voltage reference (`U3`):** **`CJ432E-N3A-ARG`** (`C47089429`, JSCJ, SOT-23, **Extended**, `Vref = 1.244 V ±0.5%`, `I_Kmin = 90 µA`). `CJ431` was rejected due to stability requirements; `CJ431` and `CJ432` share the same SOT-23 pinout. Set to **3.110 V** via `R7 = 33 kΩ` / `R6 = 22 kΩ` (**56.5 µA** divider current).
- **Kept as-is (not changed during cost optimization):** `F1` (`0603L035/16XR`, `C7496628`), `LED2` (`KT-0603G`, `C12624`), `R5` (`1 kΩ`, `C11702`), and `U1` (`PY32F071C1BT6`, blank LCSC).
- **USB-C receptacle (`J4`):** Kept `GT-USB-7010ASV` (`C2988369`, G-Switch); replaced generic `usb_type-c.zip` datasheet URL with `https://www.lcsc.com/datasheet/C2988369.pdf`.
- **JST SH connector (`J5`):** Marked **DNP**; full LCSC ordering code `SM03B-SRSS-TB(LF)(SN)` (`C160403`, JST).

## Validation Workflow
- Do not automatically run ERC/DRC after BOM-only or release-export edits unless requested; the maintainer runs DRC/ERC in KiCad and propagates schematic changes to the PCB manually.
- Always check for KiCad lock files (`~*.lck`) before modifying `.kicad_sch` or `.kicad_pcb` directly.

## Release Packaging (`release/v1/`)
### Naming Convention
Files inside `release/v<N>/` use `"Pro Micro PY32F071 - <Artifact> - V<N>.<ext>"`:
- `Pro Micro PY32F071 - Schematic - V1.pdf`
- `Pro Micro PY32F071 - Gerbers - V1.zip` (zip only; no loose gerber files)
- `Pro Micro PY32F071 - BOM - JLCPCB - V1.csv`
- `Pro Micro PY32F071 - CPL - JLCPCB - V1.csv`

### Working BOM (`kicad/v1/output/bom.csv`)
Exported via `kicad-cli sch export bom`:
- Columns: `Refs,Value,Footprint,Qty,Description,Manufacturer,MPN,LCSC,Datasheet,DNP`
- Grouped by: `Value,Footprint,MPN,LCSC`
- Includes DNP parts (labeled `DNP` in the `DNP` column) and excludes `in_bom no` logos.

### JLCPCB BOM (`Pro Micro PY32F071 - BOM - JLCPCB - V1.csv`)
- Export **directly** via `kicad-cli sch export bom` (no Python post-processing required):
  ```bash
  kicad-cli sch export bom \
    --fields 'Value,Reference,Footprint,LCSC' \
    --labels 'Comment,Designator,Footprint,LCSC Part #' \
    --group-by 'Value,Footprint,LCSC' \
    --ref-range-delimiter "" \
    --exclude-dnp \
    -o "release/v1/Pro Micro PY32F071 - BOM - JLCPCB - V1.csv" \
    "kicad/v1/pro-micro-py32f071-v1.kicad_sch"
  ```
- `--ref-range-delimiter ""` is **required** — JLCPCB rejects KiCad's hyphenated designator ranges (e.g., `C4-C6`, `R6-R8`, `R9-R11`) and requires explicit comma-separated lists.
- Excludes DNP (`J1`, `J2`, `J3`, `J5`) and `LOGO1`/`LOGO2`.
- Keeps KiCad library prefixes in `Footprint` (accepted by JLCPCB) and keeps `U1` with a blank `LCSC Part #`.

### JLCPCB Gerbers ZIP (`Pro Micro PY32F071 - Gerbers - V1.zip`)
- 4-layer Gerbers via `kicad-cli pcb export gerbers --subtract-soldermask --use-drill-file-origin`:
  - `F.Cu`, `In1.Cu`, `In2.Cu`, `B.Cu`, `F.Mask`, `B.Mask`, `F.Silkscreen`, `B.Silkscreen`, `F.Paste`, `B.Paste`, `Edge.Cuts`
- Excellon drills via `kicad-cli pcb export drill --format excellon --drill-origin absolute --excellon-units mm --excellon-separate-th --generate-map --map-format gerberx2` (separate `PTH.drl` and `NPTH.drl`).

### JLCPCB CPL (`Pro Micro PY32F071 - CPL - JLCPCB - V1.csv`)
- Generated from `kicad-cli pcb export pos --format csv --units mm --side both --use-drill-file-origin`, then post-processed to:
  - Rename headers to `Designator,Mid X,Mid Y,Layer,Rotation`
  - Append `mm` suffix (`0.0000mm`) and capitalize `Layer` (`Top`/`Bottom`)
  - Exclude DNP refs (`J1`, `J2`, `J3`, `J5`)
  - Apply KiCad → JLCPCB rotation offsets (`(raw_rot + offset) % 360`)
- Designators are one-per-row (no ranges), matching the regenerated BOM.
- All 32 populated components are on `Top`.
- KiCad PCB → JLCPCB CPL rotation offsets (`(raw_rot + offset) % 360`):

  | Footprint | Designators | Offset | Notes |
  | --- | --- | --- | --- |
  | `C_0402_1005Metric` | `C1`, `C4`–`C7`, `C10`, `C11` | `0°` | Symmetric |
  | `C_0805_2012Metric` | `C2` | `0°` | Symmetric |
  | `R_0402_1005Metric` | `R1`–`R11` | `0°` | Symmetric |
  | `Fuse_0603_1608Metric` | `F1` | `0°` | Symmetric |
  | `Crystal_SMD_3225-4Pin_3.2x2.5mm` | `Y1` | `0°` | Symmetric |
  | `SW_SPST_TS-1088-xR020` | `SW1`, `SW2` | `0°` | Symmetric |
  | `D_SOD-882` | `D2`, `D4` | `0°` | Verify polarity in JLCPCB viewer |
  | `D_SOD-323` | `D3` | `+180°` | Standard KiCad→JLCPCB SOD-323 |
  | `SOT-23` | `U3` | `+180°` | Standard KiCad→JLCPCB SOT-23 |
  | `SOT-323_SC-70` | `D1` | `+180°` | Standard KiCad→JLCPCB SOT-323 |
  | `LED_0603_1608Metric` | `LED1`–`LED3` | `0°` | Verified in JLCPCB viewer (corrected from `+180°`) |
  | `LQFP-48_7x7mm_P0.5mm` | `U1` | `+270°` | Standard KiCad→JLCPCB LQFP-48 |
  | `USB_C_Receptacle_G-Switch_GT-USB-7010ASV` | `J4` | `0°` | Verified in JLCPCB viewer (corrected from `+180°`) |
- Always visually verify polarized/IC/connector orientations (`U1`, `J4`, `D1`–`D3`, `U3`, `LED1`–`LED3`) in JLCPCB's placement viewer before ordering.

## Updating `README.md`
Keep the BOM table in `README.md` synchronized with `kicad/v1/output/bom.csv`, including each part's JLCPCB classification (`Basic`, `Preferred Extended`, `Extended`, `Extended (DNP)`, or `N/A`) and sourcing notes.

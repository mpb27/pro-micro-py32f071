# AGENT.md

Conventions, BOM decisions, and part-selection rationale for `pro-micro-py32f071`.

## Project Layout
- Active KiCad project: `kicad/v1/pro-micro-py32f071-v1.kicad_pro`
- Schematic: `kicad/v1/pro-micro-py32f071-v1.kicad_sch`
- PCB: `kicad/v1/pro-micro-py32f071-v1.kicad_pcb`
- Exported BOM: `kicad/v1/output/bom.csv`

## Schematic Field Conventions
- Custom fields added (all **hidden** on the schematic canvas):
  - `LCSC`
  - `Manufacturer`
  - `MPN`
- `Description`: Digi-Key style, **ALL CAPS**, including component technology (e.g., `RES 1K OHM 1% 1/16W 0402 THICK FILM`, `CAP CER 0.1UF 16V 10% X7R 0402 MLCC`).
- `Datasheet`:
  - Keep existing part-specific manufacturer datasheet URLs (`D2` originally had one before replacement; `U3` keeps `cj-elec.com` URL).
  - For generic-`Value` parts (resistors, capacitors, pin headers) and parts whose ordering code/datasheet was updated (`J4`, `J5`, `D2`), use `https://www.lcsc.com/datasheet/<LCSC>.pdf`.
- `Value` and `Footprint`: Keep existing values/footprints unless a specific part substitution is made (`D2` updated to `TPSP0502BAJTG`).
- Graphic symbols (`LOGO1`, `LOGO2`): Leave untouched; keep `in_bom no` so they are excluded from BOM exports.

## BOM & Part Selection Decisions
- **JLCPCB assembly preference:** Prefer **Basic** or **Preferred Extended** parts for resistors and capacitors.
  - **0.1 µF 0402 (`C1`, `C4–C6`):** `C1525` (`CL05B104KO5NNNC`, Samsung, 16 V X7R ±10%, **Basic**).
  - **1 µF 0402 (`C7`):** `C52923` (`CL05A105KA5NQNC`, Samsung, 25 V X5R ±10%, **Basic**).
  - **10 µF 0805 (`C2`):** `C15850` (`CL21A106KAYNNNE`, Samsung, 25 V X5R ±10%, **Basic**).
  - **10 pF 0402 (`C10`, `C11`):** `C32949` (`CL05C100JB5NNNC`, Samsung, 50 V C0G/NP0 ±5%, **Basic**).
  - **1 kΩ / 5.1 kΩ 0402:** UNI-ROYAL `C11702` (`0402WGF1001TCE`) and `C25905` (`0402WGF5101TCE`), both **Basic**.
  - **68 Ω 0402 (`R1`, `R2`):** UNI-ROYAL `C25131` (`0402WGF680JTCE`, **Extended**) — no Basic 68 Ω 0402 resistor exists on JLCPCB.
- **Exact MPN parts:** Keep schematic MPNs verbatim when available; flag sourcing issues instead of silently substituting.
  - **`U1` (`PY32F071C1BT6`):** Not present in LCSC/jlcsearch catalog; `LCSC` left blank (QFN-48 variant `PY32F071C1BU6TR` exists on LCSC).
- **Pin headers (`J1`/`J3` 1×12, `J2` 1×05):**
  - Marked **DNP** (unpopulated, Pro Micro style).
  - Assigned standard 2.54 mm vertical male unshrouded reference headers with 6 mm mating post (`XFCN` `PZ254V-11-12P` / `C2840012` and `PZ254V-11-05P` / `C492404`).
- **USB ESD diode (`D2`):**
  - Original `SP0502BAJT` was obsolete/low-stock on LCSC (`SP0502BAJTG` / `C207262` had only 176 in stock).
  - Replaced with **`TPSP0502BAJTG`** (`C19829474`, Tech Public, SOT-323, **unidirectional** 2-ch TVS/ESD, ~50 pF). Chosen intentionally for higher capacitance to assist with USB data-line filtering without adding extra capacitors.
  - Note: `jlcsearch` metadata mislabeled `TPSP0502BAJTG` as bidirectional; `Description` in the schematic is corrected to `UNIDIR`.
  - Documented low-capacitance alternate in `README.md`: `PESD5V0L2UU` (`C28646364`, Tech Public, SOT-323, ~0.35 pF).
- **USB-C receptacle (`J4`):** Kept `GT-USB-7010ASV` (`C2988369`, G-Switch); replaced generic `usb_type-c.zip` datasheet URL with `https://www.lcsc.com/datasheet/C2988369.pdf`.
- **Shunt voltage reference (`U3`):** Currently `CJ432` (`C2910208`, JSCJ, SOT-23). Note: consider trying **`CJ431`** in a future revision if 2.5 V is acceptable, since it wouldn't need extra resistors.
- **JST SH connector (`J5`):** Marked **DNP**; full LCSC ordering code `SM03B-SRSS-TB(LF)(SN)` (`C160403`, JST).

## Validation & Export Workflow
- Export grouped BOM CSV via `kicad-cli sch export bom` with columns:
  `Refs,Value,Footprint,Qty,Description,Manufacturer,MPN,LCSC,Datasheet,DNP`
  grouped by `Value,Footprint,MPN,LCSC`.
- Do not automatically run ERC after BOM-only edits unless requested; the maintainer reviews schematic changes and propagates them to the PCB manually.

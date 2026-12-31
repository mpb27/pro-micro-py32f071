# Cost-Reduced JLCPCB BOM Notes (V1)

Companion notes for `Pro Micro PY32F071 - BOM - JLCPCB - Cost Reduced - V1.csv`.

The main KiCad schematic (`kicad/v1/pro-micro-py32f071-v1.kicad_sch`) and standard BOM (`Pro Micro PY32F071 - BOM - JLCPCB - V1.csv`) were **left unchanged**. All 32 populated designators match the standard CPL (`Pro Micro PY32F071 - CPL - JLCPCB - V1.csv`).

## Extended Fee Summary
- Original quote had **8 Extended parts** incurring the $3 feeder fee (**$24 total**).
- This cost-reduced BOM eliminates **4 of the 8 fees**, saving **$12 per order** (plus lower unit pricing).
- Remaining Extended parts (4 × $3 = **$12**):
  1. `U1` (`PY32F071C1BT6` / quote matched `PY32F072C1BT6` `C22439087`) — kept as-is.
  2. `U3` (`CJ432E-N3A-ARG`, `C47089429`) — kept over `CJ431` due to stability requirements (Vref = 1.244 V ±0.5%, `I_Kmin` = 90 µA).
  3. `D2` (`TPSP0502BAJTG`, `C19829474`) — SOT-323 unidirectional 2-ch ESD/TVS (~50 pF).
  4. `J4` (`GT-USB-7010ASV`, `C2988369`) — USB 2.0 Type-C 16-pin receptacle.

## Changes Made vs. Standard V1 BOM

| Refs | Original Part | Cost-Reduced Part | LCSC | JLCPCB Type | Fee Saved | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `R1, R2` | `0402WGF680JTCE` (68 Ω, `C25131`) | `0402WGF510JTCE` (51 Ω) | `C25125` | Preferred Extended | **$3** | 1% 1/16 W 0402 thick film. Stock: ~1.03M. |
| `LED2` | `KT-0603G` (green, `C12624`) | `NCD0603Y2` (yellow, same as `LED1`) | `C89811` | Preferred Extended | **$3** | Reuses `LED1` reel; both `LED1` and `LED2` become yellow. |
| `F1` | `0603L035/16XR` (350 mA PPTC, `C7496628`) | `0603WAF0000T5E` (0 Ω 0603 resistor) | `C21189` | Basic | **$3** | Removes overcurrent resettable fuse protection (direct jumper). |
| `D1` | `BAV70W` (SOT-323, `C68980`) | `BAT54CW` (SOT-323 dual common-cathode Schottky) | `C22392482` | Preferred Extended | **$3** | Lower Vf (~0.3 V) clips USB D+/D− to ~3.3 V with the 3.0 V shunt. Exact same SOT-323 common-cathode pads (`1=/USB_DM`, `2=/USB_DP`, `3=/+2V5-SHUNT`). Stock: ~258k. |
| `U3` | `CJ432` (SOT-23, `C2910208`) | `CJ432E-N3A-ARG` (SOT-23, 1.244 V ±0.5% ref) | `C47089429` | Extended | $0 | Kept over `CJ431` for stability (`I_Kmin` = 90 µA). Set to **3.11 V** via `R7`/`R6` divider. Stock: ~3,769. |
| `R7` | `0402WGF5101TCE` (5.1 kΩ, `C25905`) | `0402WGF3302TCE` (33 kΩ 0402) | `C25779` | Basic | $0 | Top divider resistor (`K` → `REF`). Stock: ~1.40M. |
| `R6` | `0402WGF5101TCE` (5.1 kΩ, `C25905`) | `0402WGF2202TCE` (22 kΩ 0402) | `C25768` | Basic | $0 | Bottom divider resistor (`REF` → `GND`). Gives `1.244 × (1 + 33/22)` = **3.110 V**; divider current **56.5 µA**. Stock: ~1.47M. |
| `R5` | `0402WGF1001TCE` (1 kΩ, `C11702`) | `0402WGF1001TCE` (1 kΩ, unchanged) | `C11702` | Basic | $0 | Kept at 1 kΩ (`CJ432E` only needs `I_Kmin` = 90 µA). |
| `R11` | `0402WGF1001TCE` (1 kΩ, `C11702`) | `0402WGF3300TCE` (330 Ω 0402) | `C25104` | Basic | $0 | Reduced to 330 Ω (stock: ~1.93M). |

## Notes Before Uploading to JLCPCB
1. **`U1` (`PY32F071C1BT6`):** Left blank in `LCSC Part #` to match the schematic; select `PY32F072C1BT6` (`C22439087`) or your desired MCU in the JLCPCB BOM tool during checkout.
2. **`F1` (`0 Ω` jumper):** Replaces the 350 mA resettable fuse with a solid 0 Ω jumper — no overcurrent protection.
3. **`D3` and `LED1`/`LED2` fee waiver:** Both `C7420329` (`D3`) and `C89811` (`LED1`/`LED2`) are marked **Preferred Extended** in `jlcsearch` (no $3 fee), but confirm in the live JLCPCB quote.
4. **CPL compatibility:** No designators are added or removed vs. the standard V1 BOM, so `Pro Micro PY32F071 - CPL - JLCPCB - V1.csv` works as-is.

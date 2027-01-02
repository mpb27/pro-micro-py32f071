# Cost-Reduced JLCPCB BOM Notes (V1)

Companion notes for `Pro Micro PY32F071 - BOM - JLCPCB - Cost Reduced - V1.csv`.

This BOM matches the updated standard V1 BOM (`Pro Micro PY32F071 - BOM - JLCPCB - V1.csv`, 35 populated parts) with the exceptions listed below. All 35 designators match `Pro Micro PY32F071 - CPL - JLCPCB - V1.csv` directly.

## Extended Fee Summary
- The updated standard V1 BOM includes the latest passive and cost-optimization updates (`C7` `22u` 0603, `D1` `BAT54CW`, `D2/D4` `H5VU10U`, `R1/R2` `75 Ω`, `R3–R5/R8–R11` `5.1 kΩ`, `R6` `20 kΩ`, `R7` `27 kΩ`, `R12` `330 Ω`, `R13` `1 Ω`, `U3` `CJ432E-N3A-ARG`), leaving **5 Extended parts** (**$15** in feeder fees).
- This cost-reduced BOM eliminates **2 more Extended fees**, saving **$6 per order** (plus lower unit pricing).
- Remaining Extended parts (3 × $3 = **$9**):
  1. `U1` (`PY32F072C1BT6`, `C22439087`) — filled from the JLCPCB assembly quote.
  2. `U3` (`CJ432E-N3A-ARG`, `C47089429`) — SOT-23 shunt voltage reference (`Vref = 1.244 V ±0.5%`, `I_Kmin = 90 µA`). `CJ431` (`C3113`, Basic) was considered to save $3 but rejected due to stability requirements.
  3. `J4` (`GT-USB-7010ASV`, `C2988369`) — USB 2.0 Type-C 16-pin receptacle.

## Changes Made vs. Standard V1 BOM

| Refs | Standard V1 Part | Cost-Reduced Part | LCSC | JLCPCB Type | Fee Saved | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `LED2` | `KT-0603G` (green, `C12624`) | `NCD0603Y2` (yellow, same as `LED1`) | `C89811` | Preferred Extended | **$3** | Reuses `LED1` reel; both `LED1` and `LED2` become yellow. |
| `F1` | `0603L035/16XR` (350 mA PPTC, `C7496628`) | `0603WAF0000T5E` (0 Ω 0603 resistor) | `C21189` | Basic | **$3** | Replaces the 350 mA resettable fuse with a 0 Ω jumper — no overcurrent protection. |
| `U1` | `PY32F071C1BT6` (blank LCSC) | `PY32F072C1BT6` | `C22439087` | Extended | $0 | Pre-populated from the JLCPCB assembly quote. |

## Notes Before Uploading to JLCPCB
1. **`F1` (`0 Ω` jumper):** Removes resettable overcurrent protection (direct jumper).
2. **CPL compatibility:** All 35 designators match `Pro Micro PY32F071 - CPL - JLCPCB - V1.csv` as-is (no hyphenated ranges in the BOM).
3. **Verify Preferred Extended fee waivers:** Confirm `D1` (`C22392482`), `D2/D4` (`C22395519`), `D3` (`C7420329`), `LED1/LED2` (`C89811`), `R1/R2` (`C25133`), `R7` (`C25771`), and `R13` (`C25086`) remain fee-waived in the live JLCPCB quote.
4. **Verify polarity in placement viewer:** Double-check `D2`, `D4` (`H5VU10U`, `D_SOD-882`), `U1`, `J4`, `D1`, `D3`, `U3`, and `LED1`–`LED3`.

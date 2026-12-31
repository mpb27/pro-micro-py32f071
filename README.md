# pro-micro-py32f071
Pro Micro-footprint PY32F071 dev board with USB-C, SWD header, and KiCad source files.

## BOM Notes

| Refs | Qty | Value | MPN | Manufacturer | LCSC | JLCPCB Type | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1, C4–C6 | 4 | 0.1u | CL05B104KO5NNNC | Samsung Electro-Mechanics | C1525 | Basic | 16 V X7R ±10% 0402 MLCC |
| C2 | 1 | 10u | CL21A106KAYNNNE | Samsung Electro-Mechanics | C15850 | Basic | 25 V X5R ±10% 0805 MLCC |
| C7 | 1 | 1u | CL05A105KA5NQNC | Samsung Electro-Mechanics | C52923 | Basic | 25 V X5R ±10% 0402 MLCC |
| C10, C11 | 2 | 10p | CL05C100JB5NNNC | Samsung Electro-Mechanics | C32949 | Basic | 50 V C0G/NP0 ±5% 0402 MLCC |
| D1 | 1 | BAT54CW | BAT54CW | R+O | C22392482 | Preferred Extended | Dual common-cathode Schottky diode, SOT-323 (clips USB D+/D− to ~3.4 V with 3.11 V shunt) |
| D2, D4 | 2 | H5VU10U | H5VU10U | R+O | C22395519 | Preferred Extended | Single-channel unidirectional 5 V ESD/TVS, 0.8 pF, DFN1006-2L (`D_SOD-882`) |
| D3 | 1 | B5817WS | B5817WS | Hongjiacheng | C7420329 | Preferred Extended | 20 V 1 A Schottky diode, SOD-323 |
| F1 | 1 | 0603L035/16XR | 0603L035/16XR | LUTE | C7496628 | Extended | 16 V 350 mA hold / 750 mA trip PPTC, 0603 |
| J1, J3 | 2 | Conn_01x12 | PZ254V-11-12P | XFCN | C2840012 | Extended (DNP) | Marked **DNP**; reference 2.54 mm vertical male header, 6 mm post |
| J2 | 1 | Conn_01x05 | PZ254V-11-05P | XFCN | C492404 | Extended (DNP) | Marked **DNP**; reference 2.54 mm vertical male header, 6 mm post |
| J4 | 1 | GT-USB-7010ASV | GT-USB-7010ASV | G-Switch | C2988369 | Extended | USB 2.0 Type-C 16-pin receptacle, R/A SMD; LCSC datasheet URL |
| J5 | 1 | SM03B-SRSS-TB | SM03B-SRSS-TB(LF)(SN) | JST | C160403 | Extended (DNP) | Marked **DNP**; JST SH 3-pin 1.0 mm R/A shrouded header, SMD |
| LED1 | 1 | NCD0603Y2 | NCD0603Y2 | NationStar | C89811 | Preferred Extended | Yellow 595 nm 0603 SMD LED |
| LED2 | 1 | KT-0603G | KT-0603G | Hubei KENTO | C12624 | Extended | Green 525 nm 0603 SMD LED |
| LED3 | 1 | KT-0603R | KT-0603R | Hubei KENTO | C2286 | Basic | Red 645 nm 0603 SMD LED |
| R1, R2 | 2 | 51 | 0402WGF510JTCE | UNI-ROYAL | C25125 | Preferred Extended | 1% 1/16 W 0402 thick film |
| R3, R4, R8 | 3 | 5.1k | 0402WGF5101TCE | UNI-ROYAL | C25905 | Basic | 1% 1/16 W 0402 thick film |
| R5, R9, R10 | 3 | 1k | 0402WGF1001TCE | UNI-ROYAL | C11702 | Basic | 1% 1/16 W 0402 thick film |
| R6 | 1 | 22k | 0402WGF2202TCE | UNI-ROYAL | C25768 | Basic | 1% 1/16 W 0402 thick film (bottom `U3` divider; 3.11 V, 56.5 µA) |
| R7 | 1 | 33k | 0402WGF3302TCE | UNI-ROYAL | C25779 | Basic | 1% 1/16 W 0402 thick film (top `U3` divider; 3.11 V, 56.5 µA) |
| R11 | 1 | 330 | 0402WGF3300TCE | UNI-ROYAL | C25104 | Basic | 1% 1/16 W 0402 thick film |
| SW1, SW2 | 2 | TS-1088-AR02016 | TS-1088-AR02016 | XUNPU | C720477 | Basic | SPST-NO tactile switch, 3.9×3 mm SMD |
| U1 | 1 | PY32F071C1BT6 | PY32F071C1BT6 | Puya Semiconductor | — | N/A | Not in LCSC/jlcsearch catalog (QFN-48 sibling `PY32F071C1BU6TR` is listed) |
| U3 | 1 | CJ432E-N3A-ARG | CJ432E-N3A-ARG | JSCJ | C47089429 | Extended | Adjustable shunt voltage reference, SOT-23 (`Vref = 1.244 V ±0.5%`, `I_Kmin = 90 µA`; set to 3.11 V) |
| Y1 | 1 | X322516MLB4SI | X322516MLB4SI | YXC | C13738 | Basic | 16 MHz 9 pF ±10 ppm crystal, SMD3225-4P |

### Alternate Parts
* **D2 (`TPSP0502BAJTG`, LCSC `C19829474`, Tech Public):** Primary part chosen for higher capacitance (~50 pF) to assist with USB data-line filtering without extra capacitors.
  * **Alternate:** `PESD5V0L2UU` (LCSC `C28646364`, Tech Public, SOT-323) — pin-compatible low-capacitance (~0.35 pF) ESD protection diode.

## License

The hardware design files (KiCad schematics, PCB layouts, Gerbers, and BOM) in this repository are licensed under the **CERN Open Hardware Licence Version 2 - Weakly Reciprocal (CERN-OHL-W-2.0)**.

* **Commercial Use:** You are free to manufacture, modify, and sell this board, or integrate it into larger commercial products.
* **Share-Alike:** If you modify this board design and distribute it, you must publish the source files for your modifications under CERN-OHL-W-2.0.

See the [LICENSE](LICENSE) file for the full license text, or visit [cern.ch/cern-ohl](https://cern.ch) for more details.

Copyright (c) 2026 mpb27


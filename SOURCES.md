# CubeSat standards reference for cadbuildr-space

Method: PDFs were downloaded to scratch and read directly (text extraction plus rendered drawing pages). Values read off drawings are marked (dwg). Anything not opened is in section 7. Source labels used below:

- CDS14 = Cal Poly CubeSat Design Specification Rev 14.1 (CP-CDS-R14.1; drawings dated 01/23/2020, document 2022-02-09). https://www.nasa.gov/wp-content/uploads/2018/01/cubesatdesignspecificationrev14_12022-02-09.pdf
- CDS6U = 6U CDS Rev 1.0 (CP-6UCDS-1.0, 2018-06-07), superseded by CDS14. https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/6U_CDS_2018-06-07_rev_1.0.pdf
- PC104 = PC/104 Specification v2.4, Aug 2001. https://biblus.us.es/bibing/proyectos/use/abreproy/10654/fichero/DOCUMENTOS%252FPC104SPECV246.pdf (university-hosted copy)
- NRCSD = NanoRacks CubeSat Deployer IDD NR-NRCSD-S0003 (2018). https://s3vi.ndc.nasa.gov/ssri-kb/static/resources/Nanoracks-CubeSat-Deployer-NRCSD-IDD.pdf
- EXO22 = EXOpod User Manual Rev 6.0 (06.09.2022). https://www.exolaunch.com/documents/EXOpod_User_Manual_September_2022.pdf
- NOVA = EXOpod Nova User Manual Rev 1.2 (June 2024). https://www.exolaunch.com/documents/EXOpod_Nova_User_Manual_June_2024.pdf
- PSC = Planetary Systems Corp / Rocket Lab doc 2002367F, 6-Aug-2018. https://www.rocketlabusa.com/assets/Uploads/PSC/Rocket%20Lab%20PSC%20-%202002367F%20Payload%20Spec%20for%203U%206U%2012U.pdf
- PPOD = P-POD Mk III Rev E User Guide CP-PPODUG-1.0-1. https://static1.squarespace.com/static/5418c831e4b0fa4ecac1bacd/t/5806854d6b8f5b8eb57b83bd/1476822350599/P-POD_MkIIIRevE_UserGuide_CPPPODUG-1.0-1_Rev1.pdf

Coordinate convention (CDS14 2.2.1, App. B): origin at geometric centre of the CubeSat; -Z face enters the dispenser first (2.2.2); rails run along Z at the four corners. Dimension names below: X, Y = cross-section, Z = rail length.

---

## 1. CDS Rev 14.1 outer envelope (rail-to-rail), Appendix B drawings (dwg)

All drawings: title block "TOLERANCE .X ± 0.1", "ROUND ALL EDGES AND CORNERS". The tolerance applies to every dimension in the title block, with no per-dimension tolerance printed. See section 7 for the older per-size length tolerances.

| Size | X (mm) | Y (mm) | Z rail-to-rail (mm) | Drawing / page | Source |
|---|---|---|---|---|---|
| 1U | 100.0 | 100.0 | 113.5 | CDS-14-001, p.28 | CDS14 App. B p.28 |
| 1.5U | 100.0 | 100.0 | 170.2 | CDS-14-002, p.29 | CDS14 App. B p.29 |
| 2U | 100.0 | 100.0 | 227.0 | CDS-14-003, p.30 | CDS14 App. B p.30 |
| 3U | 100.0 | 100.0 | 340.5 | CDS-14-004, p.31 | CDS14 App. B p.31 |
| 6U | 226.3 | 100.0 | 366.0 | CDS-14-007, p.33 | CDS14 App. B p.33 |
| 12U | 226.3 | 226.3 | 366.0 | CDS-14-008, p.34 | CDS14 App. B p.34 |
| 3U+ | not in Rev 14.1 | | | "3U+: removed. U+: added" | CDS14 App. A change log, p.27 |

- 6U drawing shows X = 226.3 on the +Z view and Y = 100.0. 12U shows 226.3 x 226.3. Rev 14.1 does not define 6U as 340.5 long (older "6U XL" ~ 365.9 in vendor docs; see section 4).
- Standoff / rail-end protrusion beyond the +/-Z face: "(0.5 - 7.0) 0.1 MIN +/-Z FACES" on all drawings (CDS14 App. B; Note 2.2.1.2). Note 2.2.1.2 says it exists to prevent interference with neighbouring CubeSats and dispenser interfaces.
- Rails are the 4 corner bars, and Detail A (all drawings) shows the rail end face as a 6.5 MIN x 6.5 MIN square contact area.

## 2. CDS Rev 14.1 requirements (Section 2.2 / 2.3)

| Item | Value | Source |
|---|---|---|
| Rail minimum width | 8.5 mm "measured from the edge of the rail to the first protrusion on each face" (Fig. 4, Detail B "8.5 MIN" on all drawings) | CDS14 2.2.5, Fig. 4, p.12 |
| Rail edge radius | should be >= 1 mm | CDS14 2.2.7, p.13 |
| Rail surface roughness | should be < 1.6 um (typically met by proper anodize) | CDS14 2.2.6 |
| Rail end-face (standoff) contact area, +/-Z | min 6.5 mm x 6.5 mm | CDS14 2.2.8; Detail A |
| Rail contact with dispenser | at least 75% of rail length should contact dispenser rails; 25% may be recessed | CDS14 2.2.9 |
| Rail finish | hard anodized for any aluminium external surface in contact with dispenser rails (rails, standoffs) | CDS14 2.2.13, p.14 |
| Structure material | should be aluminium alloy (7075, 6061, 6082, 5005, 5052 typical) | CDS14 2.2.12 |
| Max protrusion normal to faces | 6.5 mm, measured "from the plane of the rail", on the yellow-shaded faces of the App. B drawings. Drawings: "Protrusions are allowed on the yellow faces". The yellow faces are the 4 long (+/-X, +/-Y) side faces and the +Z face. The -Z face is shown shaded differently in the isometric. | CDS14 2.2.3, App. B Note 2 |
| Tuna can (extra volume) | Dispenser-dependent; shown for 3U, 6U, 12U (optional on 6U). Drawing CDS-14-005 "U+ CUBESAT VOLUME": cylinder dia 64.0 MAX, 36 MAX long ("VALID FOR ALL U CONFIGURATIONS"), on the -Z face, centred 50 mm from the rail edges in X and Y. 3U: 1 can at 50/50. 6U and 12U: 4x dia 64.0 MAX at 4X 50 / 4X 50 offsets, can pitch 113 mm (6U) / 226 mm (12U) as shown by the "(113) 6U" and "(226) 12U" reference dims. Note: "Values are not consistent on all dispensers. The values on this drawing are conservative." | CDS14 2.2.1.3 + Fig. 3, p.11-12; App. B p.32 (dwg) |
| Deployment switches | at least 1; actuated while in dispenser; should be at or below the level of the external surface that touches the dispenser or neighbour; RBF reset on toggle | CDS14 2.3.2, 2.3.2.1-2.3.2.4, p.15 |
| Switch / spring location | Fig. 5 "Recommended Deployment Switches and Separation Spring Locations": the most common separation-mechanism placement is centred on the end of the two standoffs on the -Z face (Note 2.2.14.3). Exact switch coordinates are not tabulated. | CDS14 2.2.14.3, Fig. 5, p.14 |
| Separation spring guideline | max force < 6.7 N (1.5 lbf), stroke > 2.5 mm (0.1 in); must not extend beyond the standoff level when stowed. Required only if sharing a dispenser. | CDS14 2.2.14.1-2.2.14.4 |
| RBF pin | at least one; protrude max 6.5 mm from the rail surface when fully inserted; RBF pin and umbilical connectors "within the designated access port locations if available" | CDS14 2.3.4, 2.3.5, 2.3.5.2 |
| Access ports | Located on the dispenser (+/-X side panels on P-POD). Not on the CubeSat. | CDS14 Fig. 7 p.20; PPOD 2.2.4 |
| Deployables | constrained by the CubeSat, not the dispenser | CDS14 2.2.4 |

### Mass and CG (CDS14 Table 1 and Table 2, p.13)

| Size | Max mass (kg) | CG X (+/- cm) | CG Y (+/- cm) | CG Z (+/- cm) |
|---|---|---|---|---|
| 1U | 2.00 | 2 | 2 | 2 |
| 1.5U | 3.00 | 2 | 2 | 3 |
| 2U | 4.00 | 2 | 2 | 4.5 |
| 3U | 6.00 | 2 | 2 | 7 |
| 6U | 12.00 | 4.5 | 2 | 7 |
| 12U | 24.00 | 4.5 | 4.5 | 7 |

CG limits are "as measured from the geometric center on each major axis" (2.2.11). Masses are "typical maximum" (Note 2.2.10); larger masses are evaluated per mission (2.2.10.1). The 6U CDS Rev 1.0 also gives 12.00 kg and CG 4.5/2/7 cm (CDS6U 3.2.9, 3.2.10).

### 6U CDS Rev 1.0 differences from Rev 14.1 (superseded)

- Protrusion: "No components on the yellow shaded faces shall exceed 10 mm normal to the surface" (CDS6U 3.2.3). Rev 14.1 says 6.5 mm for all sizes. For library defaults use Rev 14.1.
- Rail min width 8.5 mm, rail radius >= 1 mm, roughness < 1.6 um, 75% contact. Same as Rev 14.1.

---

## 3. PC/104 form factor (PC104, Appendix A 16-bit module, METRIC, p.A-3)

Origin (0,0) = bottom-left corner of the board in the primary-side view, with the J1/J2 connector strip along the bottom edge. English figure on p.A-2 gives the same values in inches. 16-bit module values verified (dwg).

| Item | Value | Source |
|---|---|---|
| Board outline | 90.2 x 95.9 mm (3.550 x 3.775 in = 90.17 x 95.885 mm) | PC104 s.1 "3.550 by 3.775 inches (90 by 96 mm)"; App. A p.A-3 |
| Mounting hole dia / pad dia | 3.2 mm hole (0.125 in), 6.4 mm pad (0.250 in), 4 places | PC104 p.A-3 (dwg) |
| Hole centres (x, y) mm, ref to board bottom-left | (5.1, 5.1); (85.1, 5.1); (8.9, 90.8); (82.6, 90.8). The holes are NOT symmetric about the board centre: the top pair is 8.9 / 82.6 from the left edge, the bottom pair 5.1 / 85.1. English: (0.200,0.200), (3.350,0.200), (0.350,3.575), (3.250,3.575). | PC104 p.A-2 and p.A-3 (dwg). Read from the figure, so cross-check with a PCB footprint before cutting metal. |
| Board thickness | 1.6 mm (0.062 in) | PC104 p.A-3 side view |
| Stack spacing | 0.6 in (15 mm; 15.24 mm exact) spacers, 4 places | PC104 Fig. 1 p.4 |
| Max component height | 11.0 mm MAX on the primary side (0.435 in) and 2.5 mm MAX on the secondary side (0.100 in). The side labels on the side-view figure are visually ambiguous: confirm which side carries the connector before relying on it. | PC104 p.A-3 side view (dwg) |
| Bus connectors | P1/J1 64 pins (2 x 32), P2/J2 40 pins (2 x 20) on the 16-bit module. Pitch 0.100 in (2.54 mm) per the "2.5 TYP" dims. Stackthrough pin: 0.6 mm square, 5.0 mm / 10.7 mm tail dims shown. | PC104 s.1, p.A-3 (dwg) |
| Connector position (PC/104 proper) | along the bottom edge: J1 row starts 6.4 mm from left edge reference, 26.7 mm marker, J2 on 24.1 mm / 8.3 mm geometry; rows 12.7 / 7.6 / 10.2 mm from the bottom edge | PC104 p.A-3 (dwg), low confidence on individual labels |
| Keep-out zones for I/O connector overhang | hatched regions 12.7 mm wide on the left and right sides; the bottom region is 8.3 mm wide | PC104 p.A-3 |

### CubeSat Kit (Pumpkin) bus

Only vendor marketing pages were read; no datasheet or drawing was opened.

| Item | Value | Source |
|---|---|---|
| Connector family | "same physical connectors as the industry-proven PC/104 bus, but in an alternate physical location" | https://cubesatkit.com/content/electronics/bus.html |
| Pins | 104-pin CubeSat Kit Bus (2 headers, 2 x 26 = 52 pins each) | same page ("104-pin"); 2 x 52 inferred from the Samtec part below |
| Stack pitch | "stackable in 15mm and 25mm inter-module distances" | same page |
| Connector part | Samtec ESQ-126-xx-G-D = 52 contact, 2 row, 2.54 mm pitch socket. The "-39" stack-height code is NOT confirmed. | RS Components listings (https://uk.rs-online.com/web/p/pcb-sockets/1593156) |
| PC/104 subset | "space is provided for a subset of the PC/104 connector to enable direct power and ground feed to any PC/104 modules" | bus.html |

---

## 4. Deployer envelopes

### 4.1 Planetary Systems Corp CSD, tab interface (PSC, doc 2002367F)

Table 3-1 (p.2) and Figure 5-2 (p.4) (dwg). Dimensions are the maximum dynamic envelope, including all load cases.

| Parameter | 3U | 6U | 12U | Source |
|---|---|---|---|---|
| Max payload depth, +Y | 109.70 mm | 109.70 mm | 222.80 mm | Table 3-1 "Height" |
| Max payload width from origin, +/-X | 56.55 mm | 119.70 mm | 119.70 mm | Table 3-1 "Width" |
| Tab width (+/-X, outer to outer) | 112.7 to 113.1 | 239.0 to 239.4 | 239.0 to 239.4 | Table 3-1 |
| Tab length (+Z) | 361 to 366 | 361 to 366 | 361 to 366 | Table 3-1 |
| Ejection plate contact zone (EPY) | 100 mm | 100 mm | 213 mm | Table 3-1 |
| CG X (stowed) | -20 to +20 mm | -40 to +40 | -40 to +40 | Table 3-1 |
| CG Y | 10 to 70 mm | 10 to 70 | 55 to 125 | Table 3-1 |
| CG Z | 133 to 233 mm | 133 to 233 | 133 to 233 | Table 3-1 |
| Tab load limit | 3559 N (800 lb) | same | same | Table 3-1 (the load, not mass, is the limit) |

Tab detail (Fig 5-2 "Detail Tab, 2X", dwg):

- Tab thickness 2.95 to 3.05 mm (.116 to .120 in).
- Tab edge radius ~0.63 to 1.01 mm.
- Tab region min 10.0 mm (12.0 mm for 27U).
- Tab clamp-zone fillets R1.3 mm max, R0.8 mm max.
- Tabs: Al alloy, yield >= 56 ksi; hard anodize MIL-A-8625 Type III Class 1, dimensions apply after anodize; roughness N7 (1.6 um Ra); no holes, countersinks or protrusions on the tabs (4.1a-d, p.3).
- Min single tab piece 50 mm (Sec. 7).
- Ejection plate: -Z face contact, min contact area 0.826 mm^2 per feature, at least 3 locations enveloping CG (Fig 5-2 note 2).
- Deployment switch force <= 5.0 N total (FDS); switch change-state travel 1.3 to 12.7 mm (DDS).

### 4.2 Nanoracks NRCSD (NRCSD IDD)

| Item | Value | Source |
|---|---|---|
| Capacity | any combination of 1U to 5U up to 6U volume; or one 6U in 1x6x1U form factor | NRCSD 4.1 p.21 |
| Rail width (X and Y faces) | min 6 mm (differs from CDS 8.5 mm) | NRCSD 4.1.1(3) |
| Rail edge radius | 0.5 mm +/- 0.1 mm | 4.1.1(4) |
| +Z rail end | bare, min 6 x 6 mm | 4.1.1(5) |
| Rail end coplanarity | +/-0.1 mm | 4.1.1(6) |
| Rail length (+/-0.1) | 1U 113.50; 2U 227.00; 3U 340.50; 4U 454.00; 5U 567.5; 6U 681 to 740 mm | 4.1.1(7), p.21-22 |
| Rail extension from +/-Z faces | min 2 mm | 4.1.1(9) |
| Rail hardness / roughness | >= hard-anodized Al (Rockwell C 65-70); <= 1.6 um | 4.1.1(11), (12) |
| Envelope cross-section (Fig 4.1.1-1 p.22, Fig p.23, dwg) | Cubesat 100 +0.10/-0.10 mm; max overall width 119 max (i.e. max 9.5 mm protrusion per side from the 100 mm rail plane); 88 max between rails; 2.5 x 2.5 mm load-point notches (4X); deployer internal drawing: 121 / 100.60 / 90.90 / 2.25 | NRCSD Fig. 4.1.1-1 (two figures) |
| Tuna can | optional, needs NanoRacks approval: dia 88, length 46 max | NRCSD Fig. p.23 |
| Max mass | 1U 2.40; 2U 3.60; 3U 4.80; 4U 6.00; 5U 7.20; 6U 8.40 kg | Table 4.1.2-1 |
| CG | X +/-2 cm, Y +/-2 cm; Z +/-2 (1U), 4 (2U), 6 (3U), 8 (4U), 10 (5U), 12 (6U) cm | 4.1.2(2) |
| RBF | must be accessible via access panels on dispenser +Y face | 4.1.3 |

### 4.3 Exolaunch EXOpod and EXOpod Nova

EXO22 Table 1 (p.16) (dwg). Rail tolerance +/-0.1 mm; "no strict tolerance for all other dimensions".

| Parameter | 3U | 6U | 6U XL | 8U | 12U | 16U |
|---|---|---|---|---|---|---|
| Rail length Z (+/-0.5) | 340.5 | 340.5 | 365.9 | 454.0 | 340.5 | 454.0 |
| Rail width X (+/-0.1) | 100.0 | 226.3 | 226.3 | 226.3 | 226.3 | 226.3 |
| Rail height Y (+/-0.1) | 100.0 | 100.0 | 100.0 | 100.0 | 226.3 | 226.3 |
| Max space between rails X | 87.2 | 213.5 | 213.5 | 213.5 | 213.5 | 213.5 |
| Max space between rails Y | 87.2 | 87.2 | 87.2 | 87.2 | 213.5 | 213.5 |
| Tuna can dia | 82.0 | 82.0 | 87.0+ | 87.0 | 82.0 | 87.0 |
| Tuna can depth | 58.0 (12U-EXOpod) | 58.0 | 77.0+ | 77.0 | 58.0 | 77.0 |
| Number of tuna cans | 1 | 2 | 2 | 2 | 5 | 5 |
| Max mass (kg) | 6 | 12 | 15 | 15 | 22 | 24 (RPM) / 29 (BPM) |

Caveats on this table:

- Column/row merging in the table is ambiguous (cells span several columns). The 6U and 6U XL "Rail height Y 100" and 12U/16U "Y 226.3" were inferred from the merged cells and the Fig 11 outlines; 8U (4 x 2U = 100 x 226.3) is plausible.
- The 6U column's tuna can count (2) and mass (12 kg) are merged cells reading "2" and "12" across 6U/6UXL/8U; the 15 kg appears under the 8U column. Treat as approximate.
- Fig 11 (p.16): tuna cans centred 50 mm from the rail edges; 126.3 mm between cans; 5th centre can dia 62.0 x 60.0 deep.

Other EXOpod facts:

- Rails follow the CDS. Exolaunch only requires a min rail width of 6.4 mm (CDS: 8.5) (EXO22 4.2.1, p.29).
- Allowed protrusion from the front face, measured from the end of the rails: 3 mm (4.2.3).
- Rails must be Type III hard anodised, Ra <= 1.6 um, edges/cavities chamfered (EXO22 2.3).
- Rail parallelism 0.05 mm (Table 1).
- Rails only: EXOpod uses rails, not tabs.

EXOpod Nova (NOVA 2.3, Table 1, p.20-21): same rail cross-sections (100.0 / 226.3 +/-0.1) and between-rails dims (87.2 / 213.5). Z rail length 1U 113.5, 2U 227.0, 3U 340.5, 3U XL 365.9, 4U 454.0; 6U 340.5, 6UXL 365.9, 8U 454.0; 12U 340.5, 12UXL 365.9; 16U 454.0. Max protrusion from rail: 25.0 mm (X and Y) for 1U to 8U sized slots; 39.5 mm for 12U/16U. Max mass: 1U 2.5, 2U 4.5, 3U 7.0, 4U 9.0, 6U 14.0, 6UXL 16.0, 8U 18.0, 12U 26.0, 16U 36 kg (Nova, Falcon 9 qualified). The 12U and 16U S1 Nova has an extra 5th tuna can, 67 mm usable height x 62 mm dia. Nova note: CDS Rev 14 defines 6U/12U Z = 366 mm, while Exolaunch defines standard 6U/12U at 340.5 mm and "XL" at 365.9 mm.

### 4.4 ISISPACE ISIPOD / QuadPack (secondary sources only)

ISIS PDFs/pages were not retrievable from the sandbox (ISIS pages 404'd or blocked), so these are from web-search extracts and product pages. See section 7.

| Item | Value | Source |
|---|---|---|
| ISIPOD inner (CubeSat) envelope | 100 x 100 x 340.5 mm (3U) | https://www.isispace.nl/?p=2036 via search snippet; verify |
| ISIPOD mass | 2 kg deployer; payload nominal 3 kg, max 6 kg | satnow ISIPOD listing (secondary) |
| ISIPOD lateral extension | "inner additional envelope is 10.0 mm" and CubeSats may extend up to 9.0 mm laterally, vs 6.5 mm for CalPoly | search snippet of ISIS page (secondary) |
| QuadPack 12UXL closed / open envelope | 272 x 273 x 434.4 mm / 365.4 x 273 x 547.7 mm | https://isispace.nl/product/quadpack-deployer/ (opened) |
| QuadPack 16U closed / open envelope | 272 x 273 x 524.5 mm / 365.4 x 273 x 635.8 mm | same |
| QuadPack mass / payload | 6.6 to 8.1 kg; max payload 24 kg "can be increased" | same page (older ISIS brochure said 6-7.5 kg 12U, 7.5-9 kg 16U) |

### 4.5 Cal Poly P-POD Mk III Rev E (PPOD)

| Item | Value | Source |
|---|---|---|
| Payload capacity | 340.5 x 100 x 100 mm of deployable hardware | PPOD s.1 |
| Mass | 7.010 kg pre-deployment with 4 kg 3U payload; 3.010 kg post-deployment (so empty P-POD is 3.010 kg) | PPOD Table 2 |
| CG of P-POD | Xcg 0; Ycg 3.9 / 0.6 mm; Zcg 216.2 / 240.5 mm, from back-panel centre | PPOD Table 2 |
| Exit velocity | ~2.0 m/s for 4 kg | PPOD 2.2.5 |
| Access ports | on +/-X side panels | PPOD 2.2.4 |
| Static / dynamic envelope drawings | Appendices A and B are drawings; not read | PPOD Appendices |

---

## 5. Quick-pick defaults for the library (all CDS14 unless noted)

- Rail cross-section ("rail") 8.5 mm wide by 8.5 mm on the face is the minimum CDS contact width. The corner rail bar itself is not dimensioned in CDS14 beyond: min 8.5 mm to protrusion zone, standoff end 6.5 x 6.5 mm min, edge radius >= 1 mm. Bar thickness (the 8.5 x ~8.5 mm L-shape) is a vendor-structure choice, so it is unverified.
- Standoff: 0.5 to 7.0 mm beyond the +/-Z faces, min area 6.5 x 6.5 mm.
- Protrusion envelope: 6.5 mm outside the rail plane on yellow faces. CDS14 says this applies to the four long sides and +Z. NRCSD allows up to 9.5 mm per side (width 119 vs 100); Nova allows 25 to 39.5 mm.

## 6. Cross-check notes between sources

- 6U/12U Z: CDS14 = 366.0 mm; Exolaunch standard 6U/12U = 340.5, XL = 365.9; NRCSD 6U = 681 to 740 (a 1x6x1U stack, not CDS 6U).
- Rail min width: CDS14 8.5 mm; Exolaunch 6.4 mm; NRCSD 6 mm; 6U CDS Rev 1.0 8.5 mm.
- Edge radius: CDS14 >= 1 mm (should); NRCSD 0.5 +/- 0.1 mm.
- Protrusion: CDS14 6.5 mm; 6U CDS Rev 1.0 10 mm; NRCSD up to 9.5 mm; ISIPOD 9.0 mm; Nova 25 / 39.5 mm.
- Mass: CDS14 (1U 2.0 / 3U 6.0 / 6U 12 / 12U 24 kg) differs from NRCSD (2.4 / 4.8 / 8.4 kg for 1U / 3U / 6U) and Nova (2.5 / 7.0 / 14.0 / 26.0 kg).

## 7. NOT VERIFIED or unresolved

1. Per-dimension tolerances for 1.5U, 2U, 3U, 6U and 12U in CDS14. Drawings only show "TOLERANCE .X ± 0.1". The Rev 13 change log (reproduced in CDS14 App. A, p.25) says: 1.5U length 170.2 +/-0.1; 2U length tolerance +/-0.2; 3U and 3U+ length 340.5 +/-0.3. Rev 14 drawings do not confirm those. The "1U 100.0 +/-0.1 x 113.5 +/-0.1" assumption matches the title block only.
2. 1.5U/2U mass-CG-protrusion handling in dispensers (no vendor spec reviewed).
3. Cal Poly CDS 3U+ ("3U+" with 3U + 3U tuna can): removed in Rev 14, replaced by the U+ tuna-can drawing. Rev 12.1 / 13 3U+ values not read.
4. Rail bar cross-section (the corner bar thickness behind the 8.5 mm min width): not dimensioned in CDS14 (the drawings show rail details only as min dims).
5. Exact deployment-switch positions on the CDS standoff (Fig 5 is a picture; no coordinates). Rail-end switch hole size not given.
6. Pumpkin CubeSat Kit mechanical drawing (board outline, hole coordinates, H1/H2 connector location, Samtec stack-height suffix "-39", rod/standoff size such as M3). The Pumpkin datasheet (DS_CSK_DB_710-00297-E.pdf, ISAE SourceForge mirror) could not be downloaded from the sandbox. The 90.17 x 95.89 mm outline and 3.2 mm holes are from the generic PC/104 spec, not Pumpkin. Standoff rod diameter (M3) is unverified. PC/104 holes are 3.2 mm (0.125 in), which suits M3 but this is an inference.
7. Cubesat Kit bus connector H1/H2 position on the board (PC/104 "alternate physical location") and its pin numbering. Only "104-pin" and "15 mm / 25 mm" are verified, from Pumpkin's website.
8. ISISPACE ISIPOD / 6-POD user manual (inner envelope, outer dims, dynamic envelope, spring/plunger detail): ISIS PDFs not retrievable. Values in 4.4 are search-snippet or product-page level. The snippet's outer dims "414.1 x 130.3 x 180.8 mm" look inconsistent and were not used. 6-POD and 8U/16U ISIPOD specs not verified.
9. P-POD static/dynamic envelope drawings (PPOD Appendices A/B) not read in detail.
10. NRCSD: base ICD NR-SRD-029 (older) and the NR-SRD-063/064 rail-width change notice (reduced rail width) not read. The IDD used here (NR-NRCSD-S0003, 2018) is current.
11. Exolaunch table cell merges (4.3) were read from a rendered table image. Verify before use. EXOpod Nova Table 2 (CG limits) not read.
12. CDS14 "rail minimum length / ratio": only the 75% contact guideline (2.2.9) exists. No min rail length in mm.
13. Whether a newer CDS than Rev 14.1 exists (a draft is referenced on cubesat.org). Not checked.
14. PC/104 side-view component height (11.0 vs 2.5 mm) sides.
15. EXOpod AIR 12UXL manual (Mar 2026) and PSC ASD addendum (2004630, 6U/12U) not read.

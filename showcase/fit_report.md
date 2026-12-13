# Generic 3U: CDS fit report

Overall: **pass** against the CubeSat Design Specification (CDS rev. 14.1), checked by `sat.fit_report(deployer=pod)`.

| Check | Value | Limit | Result |
|---|---|---|---|
| Side protrusion past the rail plane | 0.15 mm | 6.5 mm | pass |
| +Z protrusion | 0.0 mm | 6.5 mm | pass |
| Board edge to rail wall | 0.558 mm | > 0 mm | pass |
| PC/104 stack height (6 levels) | 289.84 mm | 311.5 mm | pass |
| Mass | 2.8 kg | 6.0 kg | pass |
| Centre of gravity, X offset | 0.0 mm | ±20 mm | pass |
| Centre of gravity, Y offset | -0.2 mm | ±20 mm | pass |
| Centre of gravity, Z offset | -16.5 mm | ±70 mm | pass |
| Deployer slot length | 340.5 mm needed | 3U slot | pass |

Centre of gravity method: mass of each item at its bounding-box centre (estimate).

Stack, bottom-up: EPS, battery, OBC carrier, radio carrier, ADCS, payload.

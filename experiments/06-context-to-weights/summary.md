# Experiment 06 numbers (from results.json)

## Part 1, fact lesson, first pass (`part1`; mean over seeds 60, 61, 62, 63, 64; per seed in brackets)

| | direct | applied | chained | inverse | chained_1step | unrelated | neutral KL | total change |
|---|---|---|---|---|---|---|---|---|
| floor | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.05 (0.12 0.00 0.12 0.00 0.00) | 0.03 (0.00 0.00 0.00 0.12 0.00) | 0.20 (0.12 0.12 0.25 0.12 0.38) | 1.00 |  |  |
| T | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.76 (0.75 0.78 0.72 0.69 0.84) | 0.07 (0.00 0.00 0.38 0.00 0.00) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.98 | 0.091 | 0.0089 |
| O | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.72 (0.75 0.56 0.72 0.75 0.84) | 0.78 (1.00 0.12 1.00 0.75 1.00) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.97 | 0.044 | 0.0062 |
| A | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.72 (0.69 0.59 0.84 0.81 0.69) | 0.85 (0.75 1.00 1.00 0.75 0.75) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.99 | 0.046 | 0.0106 |
| L | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.77 (0.72 0.78 0.72 0.78 0.84) | 0.93 (1.00 0.88 1.00 0.88 0.88) | 0.33 (0.38 0.25 0.25 0.25 0.50) | 0.03 (0.00 0.00 0.00 0.12 0.00) | 0.91 | 0.285 | 0.0346 |
| ceiling | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.76 (0.69 0.66 0.75 0.78 0.91) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.82 (0.88 0.88 0.75 0.75 0.88) | 0.10 (0.12 0.12 0.00 0.12 0.12) |  |  |  |

Seconds per write (fact): T 97 96 96 90 91; O 97 96 96 90 91; A 100 100 102 93 94; L 156 131 139 125 109. Teacher pass: 27 25 25 24 23.

## Part 1, fact lesson, rerun with the same frozen settings, adding the tests without swap pairs (`part1_fix`; mean over seeds 60, 61, 62, 63, 64; per seed in brackets)

| | direct | applied | chained | inverse | chained_ns | inverse_ns | chained_1step | unrelated | neutral KL | total change |
|---|---|---|---|---|---|---|---|---|---|---|
| floor | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.05 (0.12 0.00 0.12 0.00 0.00) | 0.03 (0.00 0.00 0.00 0.12 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.03 (0.00 0.00 0.00 0.17 0.00) | 0.20 (0.12 0.12 0.25 0.12 0.38) | 1.00 |  |  |
| T | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.76 (0.75 0.78 0.72 0.69 0.84) | 0.07 (0.00 0.00 0.38 0.00 0.00) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 0.13 (0.00 0.17 0.50 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.98 | 0.091 | 0.0089 |
| O | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.72 (0.75 0.56 0.72 0.75 0.84) | 0.78 (1.00 0.12 1.00 0.75 1.00) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 0.77 (1.00 0.00 1.00 0.83 1.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.97 | 0.045 | 0.0062 |
| A | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.71 (0.62 0.59 0.84 0.81 0.69) | 0.82 (0.62 1.00 1.00 0.75 0.75) | 0.33 (0.38 0.25 0.25 0.25 0.50) | 0.83 (0.83 0.83 1.00 1.00 0.50) | 0.03 (0.17 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.99 | 0.046 | 0.0106 |
| L | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.76 (0.69 0.78 0.72 0.78 0.84) | 0.93 (1.00 0.88 1.00 0.88 0.88) | 0.30 (0.25 0.25 0.25 0.25 0.50) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.03 (0.00 0.00 0.00 0.12 0.00) | 0.91 | 0.283 | 0.0346 |
| ceiling | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.76 (0.69 0.66 0.75 0.78 0.91) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.82 (0.88 0.88 0.75 0.75 0.88) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.78 (0.83 0.83 0.83 0.67 0.75) | 0.10 (0.12 0.12 0.00 0.12 0.12) |  |  |  |

## Part 1, rule lesson,  (`part1`; mean over seeds 60, 61, 62, 63, 64; per seed in brackets)

| | rule_shown | rule_longer | fact_direct | unrelated | neutral KL | total change |
|---|---|---|---|---|---|---|
| floor | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.00 (0.00 0.00 0.00 0.00 0.00) | 0.07 (0.00 0.00 0.12 0.12 0.12) | 1.00 |  |  |
| T | 0.87 (0.95 0.89 0.77 0.91 0.84) | 0.08 (0.11 0.08 0.03 0.14 0.05) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 1.00 | 0.054 | 0.0071 |
| O | 0.86 (0.88 0.83 0.78 0.89 0.91) | 0.04 (0.06 0.05 0.00 0.06 0.05) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.99 | 0.048 | 0.0070 |
| A | 0.85 (0.84 0.89 0.72 0.89 0.89) | 0.04 (0.05 0.03 0.00 0.06 0.05) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.98 | 0.127 | 0.0154 |
| L | 0.87 (0.88 0.88 0.73 0.91 0.94) | 0.04 (0.02 0.06 0.02 0.06 0.06) | 1.00 (1.00 1.00 1.00 1.00 1.00) | 0.80 | 1.203 | 0.2720 |
| ceiling | 0.86 (0.84 0.86 0.73 0.92 0.92) | 0.05 (0.03 0.05 0.02 0.08 0.08) | 1.00 (1.00 1.00 1.00 1.00 1.00) |  |  |  |

Seconds per write (rule): T 122 125 112 112 111; O 125 124 113 111 110; A 127 129 118 116 116; L 193 196 187 156 158. Teacher pass: 110 108 107 96 97.

## Repeatability: first pass against the rerun, fact lesson

75 of 80 scores identical. Differences (seed, method, test, first, rerun): 60 A applied 0.69->0.62; 60 A chained 0.75->0.62; 60 A inverse 0.25->0.38; 60 L applied 0.72->0.69; 60 L inverse 0.38->0.25.

## Part 2 (mean of the four tests; rows = after writing lesson k)

### A|no-replay, seed 60
- after lesson 1: 0.62  (newest: direct 1.00, applied 0.72, chained 0.75, inverse_ns 0.00)
- after lesson 2: 0.23 0.45  (newest: direct 1.00, applied 0.53, chained 0.25, inverse_ns 0.00)
- after lesson 3: 0.18 0.20 0.34  (newest: direct 1.00, applied 0.38, chained 0.00, inverse_ns 0.00)
- after lesson 4: 0.18 0.19 0.27 0.27  (newest: direct 0.75, applied 0.22, chained 0.12, inverse_ns 0.00)
- after lesson 5: 0.11 0.12 0.27 0.16 0.16  (newest: direct 0.62, applied 0.03, chained 0.00, inverse_ns 0.00)
- after lesson 6: 0.12 0.06 0.16 0.19 0.06 0.20  (newest: direct 0.62, applied 0.19, chained 0.00, inverse_ns 0.00)
- after lesson 7: 0.12 0.12 0.12 0.13 0.12 0.18 0.22  (newest: direct 0.75, applied 0.00, chained 0.00, inverse_ns 0.12)
- after lesson 8: 0.13 0.19 0.11 0.16 0.12 0.10 0.22 0.29  (newest: direct 0.62, applied 0.16, chained 0.12, inverse_ns 0.25)
- end: unrelated 0.94, neutral KL 0.234, total change 0.0256

### A|replay, seed 60
- after lesson 1: 0.62  (newest: direct 1.00, applied 0.72, chained 0.75, inverse_ns 0.00)
- after lesson 2: 0.48 0.38  (newest: direct 0.75, applied 0.53, chained 0.25, inverse_ns 0.00)
- after lesson 3: 0.62 0.32 0.28  (newest: direct 0.75, applied 0.38, chained 0.00, inverse_ns 0.00)
- after lesson 4: 0.59 0.28 0.22 0.30  (newest: direct 0.88, applied 0.31, chained 0.00, inverse_ns 0.00)
- after lesson 5: 0.52 0.27 0.16 0.29 0.16  (newest: direct 0.38, applied 0.16, chained 0.12, inverse_ns 0.00)
- after lesson 6: 0.46 0.27 0.14 0.26 0.20 0.22  (newest: direct 0.38, applied 0.25, chained 0.00, inverse_ns 0.25)
- after lesson 7: 0.45 0.27 0.19 0.26 0.19 0.16 0.15  (newest: direct 0.38, applied 0.22, chained 0.00, inverse_ns 0.00)
- after lesson 8: 0.49 0.25 0.16 0.26 0.20 0.19 0.17 0.26  (newest: direct 0.75, applied 0.16, chained 0.00, inverse_ns 0.12)
- end: unrelated 0.99, neutral KL 0.152, total change 0.0243

### L|no-replay, seed 60
- after lesson 1: 0.67  (newest: direct 1.00, applied 0.69, chained 1.00, inverse_ns 0.00)
- after lesson 2: 0.16 0.43  (newest: direct 1.00, applied 0.47, chained 0.25, inverse_ns 0.00)
- after lesson 3: 0.17 0.16 0.24  (newest: direct 0.75, applied 0.09, chained 0.00, inverse_ns 0.12)
- after lesson 4: 0.10 0.09 0.12 0.28  (newest: direct 0.88, applied 0.12, chained 0.00, inverse_ns 0.12)
- after lesson 5: 0.05 0.06 0.03 0.19 0.00  (newest: direct 0.00, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 6: 0.06 0.06 0.03 0.12 0.00 0.12  (newest: direct 0.25, applied 0.12, chained 0.00, inverse_ns 0.12)
- after lesson 7: 0.06 0.06 0.03 0.12 0.00 0.09 0.00  (newest: direct 0.00, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 8: 0.06 0.03 0.06 0.09 0.00 0.09 0.00 0.09  (newest: direct 0.12, applied 0.12, chained 0.00, inverse_ns 0.12)
- end: unrelated 0.00, neutral KL 2.995, total change 0.1128

### L|replay, seed 60
- after lesson 1: 0.67  (newest: direct 1.00, applied 0.69, chained 1.00, inverse_ns 0.00)
- after lesson 2: 0.44 0.40  (newest: direct 1.00, applied 0.47, chained 0.12, inverse_ns 0.00)
- after lesson 3: 0.38 0.32 0.06  (newest: direct 0.25, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 4: 0.35 0.23 0.12 0.18  (newest: direct 0.25, applied 0.22, chained 0.12, inverse_ns 0.12)
- after lesson 5: 0.28 0.30 0.08 0.09 0.00  (newest: direct 0.00, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 6: 0.23 0.21 0.04 0.05 0.00 0.03  (newest: direct 0.12, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 7: 0.19 0.13 0.10 0.03 0.00 0.03 0.00  (newest: direct 0.00, applied 0.00, chained 0.00, inverse_ns 0.00)
- after lesson 8: 0.10 0.09 0.04 0.04 0.00 0.03 0.00 0.00  (newest: direct 0.00, applied 0.00, chained 0.00, inverse_ns 0.00)
- end: unrelated 0.02, neutral KL 10.182, total change 0.3758

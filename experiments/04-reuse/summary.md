# Experiment 04 summary (main, seeds 40, 41, 42)

## Cost of each skill (outside examples; >128 = failed at 128)

| seed | # | skill | brick | final step | A | B cold | C |
|---|---|---|---|---|---|---|---|
| 40 | 1 | tursa | zarn | swap_first_two | 32 | 64 | 64 |
| 40 | 2 | kluma | mip | swap_first_two | 64 | 128 | 128 |
| 40 | 3 | hask | zarn | swap_ends | 8 | 64 | 16 |
| 40 | 4 | brelo | zarn | repeat_first | 8 | 64 | 8 |
| 40 | 5 | gonif | zarn | swap_last_two | 32 | 64 | 32 |
| 40 | 6 | rufen | mip | swap_last_two | 16 | more than 128 | 8 |
| 40 | 7 | pelk | zarn | first_to_end | 8 | 64 | 8 |
| 40 | 8 | vimo | zarn | last_to_front | 16 | 64 | 16 |
| 40 | 9 | nidel | mip | repeat_first | 16 | 128 | 8 |
| 40 | 10 | dovo | mip | first_to_end | 16 | 128 | 64 |
| 40 | 11 | sefin | mip | last_to_front | 32 | 128 | 32 |
| 40 | 12 | jopa | mip | swap_ends | 16 | 128 | 8 |
| 41 | 1 | sefin | mip | last_to_front | 32 | 128 | 128 |
| 41 | 2 | gonif | zarn | swap_last_two | 32 | 64 | 32 |
| 41 | 3 | jopa | mip | swap_ends | 32 | 128 | 64 |
| 41 | 4 | dovo | mip | first_to_end | 16 | 128 | 32 |
| 41 | 5 | rufen | mip | swap_last_two | 8 | 128 | 8 |
| 41 | 6 | tursa | zarn | swap_first_two | 16 | 128 | 8 |
| 41 | 7 | brelo | zarn | repeat_first | 16 | 64 | 8 |
| 41 | 8 | pelk | zarn | first_to_end | 16 | 64 | 16 |
| 41 | 9 | hask | zarn | swap_ends | 16 | 64 | 8 |
| 41 | 10 | nidel | mip | repeat_first | 8 | 128 | 8 |
| 41 | 11 | kluma | mip | swap_first_two | 32 | 128 | 16 |
| 41 | 12 | vimo | zarn | last_to_front | 8 | 64 | 16 |
| 42 | 1 | nidel | mip | repeat_first | 32 | more than 128 | 128 |
| 42 | 2 | jopa | mip | swap_ends | 32 | 128 | 128 |
| 42 | 3 | rufen | mip | swap_last_two | 32 | 128 | 16 |
| 42 | 4 | vimo | zarn | last_to_front | 32 | 64 | 16 |
| 42 | 5 | tursa | zarn | swap_first_two | 8 | 64 | 32 |
| 42 | 6 | sefin | mip | last_to_front | 32 | 128 | 8 |
| 42 | 7 | kluma | mip | swap_first_two | 16 | 128 | 8 |
| 42 | 8 | gonif | zarn | swap_last_two | 16 | 64 | 8 |
| 42 | 9 | pelk | zarn | first_to_end | 16 | 64 | 16 |
| 42 | 10 | brelo | zarn | repeat_first | 8 | 64 | 8 |
| 42 | 11 | dovo | mip | first_to_end | 16 | 128 | 8 |
| 42 | 12 | hask | zarn | swap_ends | 8 | 64 | 8 |

## Typical cost per skill

| arm | median | mean (>128 counted as 128) | failed at 128 | skills |
|---|---|---|---|---|
| A bricks first | 16.0 | 20.7 | 0 | 36 |
| B cold (each skill alone) | 128.0 | 97.8 | 2 | 36 |
| C no bricks taught | 16.0 | 31.1 | 0 | 36 |

## Cost by position (mean over seeds, >128 counted as 128)

| position | A | C | B (same skill cold) |
|---|---|---|---|
| 1 | 32 | 107 | 107 |
| 2 | 43 | 96 | 107 |
| 3 | 24 | 32 | 107 |
| 4 | 19 | 19 | 85 |
| 5 | 16 | 24 | 85 |
| 6 | 21 | 8 | 128 |
| 7 | 13 | 8 | 85 |
| 8 | 16 | 13 | 64 |
| 9 | 16 | 11 | 85 |
| 10 | 11 | 27 | 107 |
| 11 | 27 | 19 | 128 |
| 12 | 11 | 11 | 85 |

## Running totals and break-even (A below B)

- seed 40: A [128, 160, 224, 232, 240, 272, 288, 296, 312, 328, 344, 376, 392], B [0, 64, 192, 256, 320, 384, 512, 576, 640, 768, 896, 1024, 1152], C [0, 64, 192, 208, 216, 248, 256, 264, 280, 288, 352, 384, 392]; A below B after skill: 3
- seed 41: A [128, 160, 192, 224, 240, 248, 264, 280, 296, 312, 320, 352, 360], B [0, 128, 192, 320, 448, 576, 704, 768, 832, 896, 1024, 1152, 1216], C [0, 128, 160, 224, 256, 264, 272, 280, 296, 304, 312, 328, 344]; A below B after skill: 3
- seed 42: A [128, 160, 192, 224, 256, 264, 296, 312, 328, 344, 352, 368, 376], B [0, 128, 256, 384, 448, 512, 640, 768, 832, 896, 960, 1088, 1152], C [0, 128, 256, 272, 288, 320, 328, 336, 344, 360, 368, 376, 384]; A below B after skill: 2

## Every try (arm, seed, skill: drip -> outcome at steps, fresh / working / train accuracy)

- A 40 brick zarn: resolved at 60, fresh 0.95
- A 40 brick mip: resolved at 60, fresh 0.95
- A 40 #1 tursa: 8 -> set_aside at 1020, 0.37/1.00/1.00; 16 -> resolved at 460, 0.73/1.00/1.00; 32 -> resolved at 280, 0.98/1.00/1.00
- A 40 #2 kluma: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 660, 0.02/0.02/1.00; 32 -> set_aside at 580, 0.49/0.50/1.00; 64 -> resolved at 340, 0.84/0.84/1.00
- A 40 #3 hask: 8 -> set_aside at 900, 0.87/0.99/1.00
- A 40 #4 brelo: 8 -> resolved at 280, 1.00/1.00/1.00
- A 40 #5 gonif: 8 -> set_aside at 620, 0.11/1.00/1.00; 16 -> set_aside at 1120, 0.59/1.00/1.00; 32 -> resolved at 460, 0.88/1.00/1.00
- A 40 #6 rufen: 8 -> set_aside at 720, 0.34/0.54/1.00; 16 -> resolved at 280, 0.87/0.93/1.00
- A 40 #7 pelk: 8 -> resolved at 280, 0.85/1.00/1.00
- A 40 #8 vimo: 8 -> set_aside at 860, 0.76/1.00/1.00; 16 -> resolved at 300, 0.86/0.97/1.00
- A 40 #9 nidel: 8 -> set_aside at 680, 0.73/0.75/1.00; 16 -> resolved at 280, 0.95/0.99/1.00
- A 40 #10 dovo: 8 -> set_aside at 860, 0.52/0.93/1.00; 16 -> set_aside at 580, 0.94/0.98/1.00
- A 40 #11 sefin: 8 -> set_aside at 640, 0.76/0.98/1.00; 16 -> set_aside at 800, 0.66/1.00/1.00; 32 -> resolved at 280, 0.98/0.98/1.00
- A 40 #12 jopa: 8 -> set_aside at 600, 0.30/0.99/1.00; 16 -> resolved at 400, 0.84/0.95/1.00
- A 41 brick zarn: resolved at 60, fresh 0.98
- A 41 brick mip: resolved at 120, fresh 0.99
- A 41 #1 sefin: 8 -> set_aside at 580, 0.00/0.03/1.00; 16 -> set_aside at 600, 0.31/0.37/1.00; 32 -> resolved at 280, 0.93/0.98/1.00
- A 41 #2 gonif: 8 -> set_aside at 940, 0.52/1.00/1.00; 16 -> set_aside at 620, 0.79/0.99/1.00; 32 -> resolved at 320, 0.98/1.00/1.00
- A 41 #3 jopa: 8 -> set_aside at 640, 0.45/0.87/1.00; 16 -> set_aside at 580, 0.67/0.90/1.00; 32 -> resolved at 420, 0.94/0.99/1.00
- A 41 #4 dovo: 8 -> set_aside at 1100, 0.68/0.97/1.00; 16 -> resolved at 460, 0.88/0.98/1.00
- A 41 #5 rufen: 8 -> set_aside at 880, 0.91/1.00/1.00
- A 41 #6 tursa: 8 -> set_aside at 580, 0.12/1.00/1.00; 16 -> resolved at 400, 0.84/1.00/1.00
- A 41 #7 brelo: 8 -> set_aside at 740, 0.72/1.00/1.00; 16 -> resolved at 280, 0.99/1.00/1.00
- A 41 #8 pelk: 8 -> set_aside at 680, 0.65/0.98/1.00; 16 -> resolved at 280, 0.90/1.00/1.00
- A 41 #9 hask: 8 -> set_aside at 700, 0.43/0.96/1.00; 16 -> resolved at 340, 0.88/1.00/1.00
- A 41 #10 nidel: 8 -> resolved at 460, 0.95/1.00/1.00
- A 41 #11 kluma: 8 -> set_aside at 620, 0.74/0.99/1.00; 16 -> set_aside at 740, 0.78/0.92/1.00; 32 -> resolved at 360, 0.88/0.98/1.00
- A 41 #12 vimo: 8 -> resolved at 480, 0.84/1.00/1.00
- A 42 brick zarn: resolved at 60, fresh 0.98
- A 42 brick mip: resolved at 120, fresh 0.88
- A 42 #1 nidel: 8 -> set_aside at 640, 0.07/0.09/1.00; 16 -> set_aside at 680, 0.55/0.55/1.00; 32 -> set_aside at 620, 0.93/0.94/1.00
- A 42 #2 jopa: 8 -> set_aside at 820, 0.50/0.41/1.00; 16 -> set_aside at 940, 0.77/0.77/1.00; 32 -> resolved at 480, 0.94/0.95/1.00
- A 42 #3 rufen: 8 -> set_aside at 580, 0.49/0.98/1.00; 16 -> set_aside at 620, 0.50/1.00/1.00; 32 -> resolved at 280, 0.95/0.99/1.00
- A 42 #4 vimo: 8 -> set_aside at 980, 0.09/1.00/1.00; 16 -> set_aside at 760, 0.72/1.00/1.00; 32 -> set_aside at 580, 0.84/1.00/1.00
- A 42 #5 tursa: 8 -> resolved at 560, 1.00/1.00/1.00
- A 42 #6 sefin: 8 -> set_aside at 800, 0.38/1.00/1.00; 16 -> set_aside at 700, 0.77/1.00/1.00; 32 -> resolved at 280, 0.91/0.96/1.00
- A 42 #7 kluma: 8 -> set_aside at 580, 0.77/1.00/1.00; 16 -> resolved at 520, 0.89/1.00/1.00
- A 42 #8 gonif: 8 -> resolved at 980, 0.76/1.00/1.00; 16 -> resolved at 280, 0.97/1.00/1.00
- A 42 #9 pelk: 8 -> set_aside at 760, 0.67/1.00/1.00; 16 -> resolved at 320, 0.92/1.00/1.00
- A 42 #10 brelo: 8 -> resolved at 280, 0.90/0.91/1.00
- A 42 #11 dovo: 8 -> set_aside at 640, 0.69/1.00/1.00; 16 -> resolved at 580, 0.86/0.98/1.00
- A 42 #12 hask: 8 -> resolved at 280, 0.92/1.00/1.00
- B 40 #1 tursa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 620, 0.16/0.16/1.00; 64 -> resolved at 280, 0.99/0.99/1.00
- B 40 #2 kluma: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.01/0.01/1.00; 64 -> set_aside at 580, 0.02/0.02/1.00; 128 -> resolved at 520, 0.88/0.88/1.00
- B 40 #3 hask: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 660, 0.05/0.05/1.00; 64 -> set_aside at 580, 0.90/0.91/1.00
- B 40 #4 brelo: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 820, 0.05/0.05/1.00; 64 -> resolved at 280, 0.98/0.98/1.00
- B 40 #5 gonif: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 1340, 0.35/0.41/1.00; 64 -> resolved at 280, 0.97/0.98/1.00
- B 40 #6 rufen: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.03/0.03/1.00; 128 -> set_aside at 600, 0.65/0.65/1.00
- B 40 #7 pelk: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 620, 0.27/0.29/1.00; 64 -> resolved at 280, 0.90/0.91/1.00
- B 40 #8 vimo: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.12/0.13/1.00; 64 -> resolved at 280, 0.95/0.95/1.00
- B 40 #9 nidel: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.16/0.16/1.00; 128 -> resolved at 280, 1.00/1.00/1.00
- B 40 #10 dovo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.02/0.02/1.00; 128 -> set_aside at 580, 0.84/0.87/1.00
- B 40 #11 sefin: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.04/0.04/1.00; 128 -> resolved at 280, 0.96/0.96/1.00
- B 40 #12 jopa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 680, 0.05/0.05/1.00; 128 -> resolved at 280, 0.94/0.94/1.00
- B 41 #1 sefin: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.04/0.04/1.00; 128 -> resolved at 280, 0.80/0.80/0.99
- B 41 #2 gonif: 8 -> set_aside at 580, 0.00/0.01/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 680, 0.20/0.20/1.00; 64 -> resolved at 280, 0.96/0.96/1.00
- B 41 #3 jopa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.05/0.05/1.00; 128 -> resolved at 280, 0.88/0.88/1.00
- B 41 #4 dovo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.01/0.01/1.00; 128 -> set_aside at 760, 0.82/0.84/1.00
- B 41 #5 rufen: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 740, 0.02/0.02/1.00; 128 -> set_aside at 840, 0.87/0.88/1.00
- B 41 #6 tursa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.15/0.16/1.00; 64 -> set_aside at 580, 0.77/0.78/1.00; 128 -> resolved at 280, 1.00/1.00/1.00
- B 41 #7 brelo: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 580, 0.02/0.02/1.00; 32 -> set_aside at 820, 0.12/0.13/1.00; 64 -> set_aside at 620, 0.92/0.92/1.00
- B 41 #8 pelk: 8 -> set_aside at 600, 0.01/0.01/1.00; 16 -> set_aside at 600, 0.00/0.01/1.00; 32 -> set_aside at 680, 0.25/0.28/1.00; 64 -> resolved at 280, 0.88/0.89/1.00
- B 41 #9 hask: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.01/1.00; 32 -> set_aside at 580, 0.07/0.09/1.00; 64 -> resolved at 280, 0.99/0.99/1.00
- B 41 #10 nidel: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 600, 0.09/0.09/1.00; 128 -> resolved at 280, 0.95/0.95/1.00
- B 41 #11 kluma: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.02/0.02/1.00; 128 -> set_aside at 580, 0.90/0.90/1.00
- B 41 #12 vimo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 800, 0.09/0.09/1.00; 64 -> set_aside at 940, 0.92/0.94/1.00
- B 42 #1 nidel: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.01/0.01/1.00; 64 -> set_aside at 580, 0.02/0.02/1.00; 128 -> set_aside at 580, 0.77/0.77/1.00
- B 42 #2 jopa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.02/0.02/1.00; 128 -> set_aside at 620, 0.87/0.87/1.00
- B 42 #3 rufen: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.00/0.00/1.00; 128 -> set_aside at 720, 0.90/0.91/1.00
- B 42 #4 vimo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.03/0.03/1.00; 64 -> resolved at 280, 0.97/0.97/1.00
- B 42 #5 tursa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 1060, 0.26/0.26/1.00; 64 -> resolved at 280, 0.97/0.97/1.00
- B 42 #6 sefin: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 600, 0.02/0.02/1.00; 128 -> resolved at 420, 0.83/0.83/1.00
- B 42 #7 kluma: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.00/0.00/1.00; 128 -> resolved at 280, 0.89/0.89/1.00
- B 42 #8 gonif: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.02/0.02/1.00; 32 -> set_aside at 1400, 0.54/0.56/1.00; 64 -> set_aside at 580, 0.98/0.98/1.00
- B 42 #9 pelk: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.09/0.09/1.00; 64 -> set_aside at 1020, 0.95/0.95/1.00
- B 42 #10 brelo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.02/0.02/1.00; 32 -> set_aside at 760, 0.30/0.30/1.00; 64 -> resolved at 280, 0.92/0.92/1.00
- B 42 #11 dovo: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 580, 0.00/0.00/1.00; 128 -> set_aside at 780, 0.89/0.89/1.00
- B 42 #12 hask: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.07/0.09/1.00; 64 -> resolved at 280, 0.88/0.89/1.00
- C 40 #1 tursa: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.12/0.12/1.00; 64 -> resolved at 280, 1.00/1.00/1.00
- C 40 #2 kluma: 8 -> set_aside at 580, 0.01/0.01/1.00; 16 -> set_aside at 600, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.12/0.12/1.00; 64 -> set_aside at 780, 0.77/0.77/1.00; 128 -> resolved at 280, 0.99/0.99/1.00
- C 40 #3 hask: 8 -> set_aside at 580, 0.14/0.91/1.00; 16 -> resolved at 360, 0.91/1.00/1.00
- C 40 #4 brelo: 8 -> resolved at 460, 0.98/0.98/1.00
- C 40 #5 gonif: 8 -> set_aside at 800, 0.09/1.00/1.00; 16 -> set_aside at 620, 0.41/0.95/1.00; 32 -> resolved at 280, 0.96/1.00/1.00
- C 40 #6 rufen: 8 -> resolved at 340, 0.84/1.00/1.00
- C 40 #7 pelk: 8 -> resolved at 400, 0.91/1.00/1.00
- C 40 #8 vimo: 8 -> set_aside at 680, 0.26/1.00/1.00; 16 -> resolved at 280, 0.89/1.00/1.00
- C 40 #9 nidel: 8 -> resolved at 320, 0.96/1.00/1.00
- C 40 #10 dovo: 8 -> set_aside at 640, 0.64/0.99/1.00; 16 -> set_aside at 580, 0.72/0.98/1.00; 32 -> set_aside at 580, 0.71/1.00/1.00; 64 -> resolved at 340, 0.93/1.00/1.00
- C 40 #11 sefin: 8 -> resolved at 320, 0.66/0.99/1.00; 16 -> resolved at 420, 0.74/0.99/1.00; 32 -> resolved at 280, 0.91/1.00/1.00
- C 40 #12 jopa: 8 -> resolved at 380, 0.91/1.00/1.00
- C 41 #1 sefin: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.00/0.00/1.00; 32 -> set_aside at 580, 0.00/0.00/1.00; 64 -> set_aside at 700, 0.09/0.09/1.00; 128 -> resolved at 280, 0.93/0.93/1.00
- C 41 #2 gonif: 8 -> set_aside at 720, 0.02/0.14/1.00; 16 -> set_aside at 940, 0.70/0.99/1.00; 32 -> resolved at 500, 0.95/0.99/1.00
- C 41 #3 jopa: 8 -> set_aside at 620, 0.59/0.99/1.00; 16 -> set_aside at 680, 0.78/0.99/1.00; 32 -> resolved at 280, 0.79/0.86/0.97; 64 -> resolved at 340, 0.99/0.99/1.00
- C 41 #4 dovo: 8 -> set_aside at 580, 0.78/1.00/1.00; 16 -> resolved at 620, 0.77/1.00/1.00; 32 -> resolved at 280, 0.91/1.00/1.00
- C 41 #5 rufen: 8 -> resolved at 540, 0.89/0.99/1.00
- C 41 #6 tursa: 8 -> resolved at 280, 0.94/1.00/1.00
- C 41 #7 brelo: 8 -> resolved at 520, 0.95/1.00/1.00
- C 41 #8 pelk: 8 -> set_aside at 600, 0.47/0.84/1.00; 16 -> resolved at 300, 0.81/0.99/1.00
- C 41 #9 hask: 8 -> resolved at 320, 0.94/0.98/1.00
- C 41 #10 nidel: 8 -> resolved at 300, 0.97/1.00/1.00
- C 41 #11 kluma: 8 -> set_aside at 840, 0.70/1.00/1.00; 16 -> resolved at 400, 0.88/0.97/1.00
- C 41 #12 vimo: 8 -> set_aside at 1140, 0.73/0.99/1.00; 16 -> resolved at 280, 0.91/0.99/1.00
- C 42 #1 nidel: 8 -> set_aside at 580, 0.00/0.00/1.00; 16 -> set_aside at 580, 0.01/0.01/1.00; 32 -> set_aside at 580, 0.01/0.01/1.00; 64 -> set_aside at 580, 0.01/0.01/1.00; 128 -> set_aside at 660, 0.95/0.95/1.00
- C 42 #2 jopa: 8 -> set_aside at 580, 0.06/0.43/1.00; 16 -> set_aside at 640, 0.11/0.48/1.00; 32 -> set_aside at 760, 0.55/0.61/1.00; 64 -> set_aside at 660, 0.80/0.80/1.00; 128 -> resolved at 280, 0.98/0.98/1.00
- C 42 #3 rufen: 8 -> set_aside at 640, 0.32/0.98/1.00; 16 -> resolved at 440, 0.82/0.95/1.00
- C 42 #4 vimo: 8 -> set_aside at 660, 0.23/0.24/1.00; 16 -> set_aside at 640, 0.85/0.87/1.00
- C 42 #5 tursa: 8 -> set_aside at 1360, 0.63/0.87/1.00; 16 -> resolved at 360, 0.77/0.91/1.00; 32 -> resolved at 280, 1.00/1.00/1.00
- C 42 #6 sefin: 8 -> resolved at 520, 0.89/0.98/1.00
- C 42 #7 kluma: 8 -> resolved at 440, 0.91/0.99/1.00
- C 42 #8 gonif: 8 -> resolved at 280, 0.96/1.00/1.00
- C 42 #9 pelk: 8 -> set_aside at 600, 0.70/1.00/1.00; 16 -> set_aside at 580, 0.88/0.97/1.00
- C 42 #10 brelo: 8 -> resolved at 280, 0.98/1.00/1.00
- C 42 #11 dovo: 8 -> resolved at 520, 0.88/0.98/1.00
- C 42 #12 hask: 8 -> resolved at 780, 0.88/1.00/1.00

## Before training on a new skill: working line and answer already right (wake set, first try)

| arm | seed | #1 | #2 | #3 | #4 | #5 | #6 | #7 | #8 | #9 | #10 | #11 | #12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 40 | 0.97/0.00 | 0.00/0.00 | 0.28/0.12 | 0.97/0.00 | 1.00/0.00 | 0.00/0.00 | 0.16/0.00 | 1.00/0.00 | 0.00/0.00 | 0.88/0.03 | 1.00/0.00 | 0.97/0.03 |
| A | 41 | 0.00/0.00 | 0.00/0.00 | 0.00/0.06 | 0.97/0.00 | 1.00/0.00 | 0.00/0.00 | 0.03/0.00 | 1.00/0.00 | 1.00/0.06 | 0.00/0.00 | 0.00/0.00 | 0.00/0.00 |
| A | 42 | 0.00/0.00 | 0.28/0.00 | 0.88/0.00 | 0.00/0.00 | 1.00/0.00 | 0.88/0.00 | 0.00/0.00 | 0.00/0.00 | 0.97/0.00 | 0.97/0.00 | 0.00/0.00 | 0.00/0.00 |
| C | 40 | 0.00/0.00 | 0.00/0.00 | 0.06/0.00 | 0.97/0.00 | 0.81/0.00 | 0.00/0.00 | 1.00/0.00 | 1.00/0.00 | 0.00/0.00 | 0.00/0.00 | 0.00/0.00 | 1.00/0.03 |
| C | 41 | 0.00/0.00 | 0.00/0.00 | 1.00/0.00 | 1.00/0.00 | 1.00/0.00 | 0.00/0.00 | 0.41/0.00 | 0.00/0.00 | 0.91/0.00 | 0.00/0.00 | 1.00/0.00 | 0.00/0.00 |
| C | 42 | 0.00/0.00 | 0.50/0.00 | 0.97/0.00 | 0.00/0.00 | 0.00/0.00 | 0.00/0.00 | 0.97/0.00 | 0.00/0.00 | 1.00/0.00 | 1.00/0.00 | 0.00/0.00 | 0.00/0.00 |

## Arm C: can it do zarn and mip as tasks of their own (never taught), after each skill

| seed | #1 | #2 | #3 | #4 | #5 | #6 | #7 | #8 | #9 | #10 | #11 | #12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | 0.12/0.00 | 0.01/0.00 | 0.08/0.06 | 0.14/0.02 | 0.27/0.07 | 0.30/0.00 | 0.07/0.00 | 0.08/0.00 | 0.02/0.01 | 0.05/0.00 | 0.00/0.02 | 0.09/0.00 |
| 41 | 0.05/0.00 | 0.02/0.01 | 0.05/0.02 | 0.02/0.05 | 0.03/0.01 | 0.02/0.00 | 0.02/0.01 | 0.03/0.02 | 0.04/0.10 | 0.02/0.05 | 0.03/0.00 | 0.05/0.05 |
| 42 | 0.00/0.00 | 0.07/0.07 | 0.07/0.04 | 0.09/0.07 | 0.02/0.07 | 0.06/0.05 | 0.05/0.09 | 0.02/0.04 | 0.00/0.02 | 0.00/0.01 | 0.06/0.06 | 0.00/0.00 |

## Kept at the end of the run (fresh 128, answer line)

- A 40: zarn 1.00, mip 0.94; skills when learned mean 0.90, at the end mean 0.58, at or above 80%: 3 of 12; tursa 1.00, kluma 0.95, hask 0.11, brelo 0.70, gonif 0.70, rufen 0.51, pelk 0.43, vimo 0.38, nidel 0.66, dovo 0.61, sefin 0.05, jopa 0.84
- A 41: zarn 0.98, mip 0.99; skills when learned mean 0.91, at the end mean 0.77, at or above 80%: 8 of 12; sefin 0.94, gonif 0.70, jopa 0.82, dovo 0.51, rufen 0.51, tursa 0.92, brelo 0.99, pelk 0.84, hask 0.33, nidel 0.97, kluma 0.88, vimo 0.84
- A 42: zarn 1.00, mip 0.98; skills when learned mean 0.92, at the end mean 0.82, at or above 80%: 8 of 12; nidel 0.95, jopa 0.98, rufen 0.94, vimo 0.95, tursa 0.86, sefin 0.63, kluma 0.86, gonif 0.74, pelk 0.84, brelo 0.45, dovo 0.71, hask 0.92
- C 40: zarn 0.09, mip 0.00; skills when learned mean 0.93, at the end mean 0.71, at or above 80%: 6 of 12; tursa 1.00, kluma 1.00, hask 0.94, brelo 0.44, gonif 0.94, rufen 0.59, pelk 0.32, vimo 0.64, nidel 0.38, dovo 0.97, sefin 0.37, jopa 0.91
- C 41: zarn 0.05, mip 0.05; skills when learned mean 0.92, at the end mean 0.64, at or above 80%: 5 of 12; sefin 0.98, gonif 0.92, jopa 0.94, dovo 0.20, rufen 0.30, tursa 0.13, brelo 0.80, pelk 0.55, hask 0.64, nidel 0.56, kluma 0.79, vimo 0.91
- C 42: zarn 0.00, mip 0.00; skills when learned mean 0.91, at the end mean 0.64, at or above 80%: 5 of 12; nidel 1.00, jopa 0.98, rufen 0.84, vimo 0.05, tursa 0.78, sefin 0.02, kluma 0.73, gonif 0.27, pelk 0.73, brelo 0.86, dovo 0.49, hask 0.88

## Time

- A 40: 60 min in sleeps, 26 tries
- A 41: 57 min in sleeps, 25 tries
- A 42: 55 min in sleeps, 26 tries
- B 40: 123 min in sleeps, 54 tries
- B 41: 129 min in sleeps, 55 tries
- B 42: 120 min in sleeps, 54 tries
- C 40: 58 min in sleeps, 28 tries
- C 41: 60 min in sleeps, 26 tries
- C 42: 62 min in sleeps, 25 tries

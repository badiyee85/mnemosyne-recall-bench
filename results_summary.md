## Pooled over 8 synthetic banks (736 questions per arm)

| arm | Rank 1 | Top 3 | Top 5 | MRR | tokens per query |
|---|---|---|---|---|---|
| main | 24.3% | 71.9% | 79.6% | 0.482 | 113 |
| main_repeat | 24.3% | 71.9% | 79.6% | 0.482 | 113 |
| prefix_on | 51.5% | 69.6% | 81.5% | 0.621 | 141 |
| mid_on | 54.2% | 76.2% | 80.7% | 0.653 | 103 |
| fix_off | 24.3% | 71.9% | 79.6% | 0.482 | 113 |
| fix_on | 54.2% | 76.2% | 80.2% | 0.652 | 101 |

## By question class (Rank 1 / Top 5)

| arm | canonical (n=128) | persona (n=128) | fact (n=224) | chat (n=192) |
|---|---|---|---|---|
| main | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 83.3% |
| main_repeat | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 83.3% |
| prefix_on | 86.7% / 94.5% | 43.0% / 56.2% | 80.4% / 94.6% | 0.0% / 74.5% |
| mid_on | 72.7% / 94.5% | 17.2% / 34.4% | 80.4% / 97.3% | 35.9% / 82.8% |
| fix_off | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 83.3% |
| fix_on | 72.7% / 94.5% | 17.2% / 31.2% | 80.4% / 97.3% | 35.9% / 83.3% |

## Unanswerable questions (nothing stored answers them): canonical rows shown in the top 5

| arm | questions | canonical row at Rank 1 | canonical rows shown (total) |
|---|---|---|---|
| main | 64 | 41 | 51 |
| main_repeat | 64 | 41 | 51 |
| prefix_on | 64 | 43 | 98 |
| mid_on | 64 | 31 | 50 |
| fix_off | 64 | 41 | 51 |
| fix_on | 64 | 31 | 50 |

## Per bank: Rank 1 / Top 5

| bank | main | main_repeat | prefix_on | mid_on | fix_off | fix_on |
|---|---|---|---|---|---|---|
| seed1 | 25.0% / 84.5% | 25.0% / 84.5% | 51.2% / 82.1% | 53.6% / 83.3% | 25.0% / 84.5% | 53.6% / 83.3% |
| seed2 | 23.8% / 79.8% | 23.8% / 79.8% | 52.4% / 84.5% | 54.8% / 81.0% | 23.8% / 79.8% | 54.8% / 79.8% |
| seed3 | 26.2% / 84.5% | 26.2% / 84.5% | 54.8% / 79.8% | 60.7% / 83.3% | 26.2% / 84.5% | 60.7% / 83.3% |
| seed4 | 29.8% / 77.4% | 29.8% / 77.4% | 51.2% / 78.6% | 58.3% / 76.2% | 29.8% / 77.4% | 58.3% / 76.2% |
| seed5 | 22.6% / 72.6% | 22.6% / 72.6% | 51.2% / 77.4% | 51.2% / 76.2% | 22.6% / 72.6% | 51.2% / 76.2% |
| seed6 | 20.2% / 81.0% | 20.2% / 81.0% | 53.6% / 88.1% | 53.6% / 83.3% | 20.2% / 81.0% | 53.6% / 83.3% |
| seed7 | 23.8% / 79.8% | 23.8% / 79.8% | 52.4% / 82.1% | 54.8% / 82.1% | 23.8% / 79.8% | 54.8% / 81.0% |
| seed8 | 22.6% / 77.4% | 22.6% / 77.4% | 45.2% / 79.8% | 46.4% / 79.8% | 22.6% / 77.4% | 46.4% / 78.6% |

## Paired comparison against the baseline (answerable questions)

| arm | Rank 1 change (95% bootstrap interval) | Top 5 change | questions better / worse by rank | tokens change |
|---|---|---|---|---|
| main_repeat | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| prefix_on | +27.2 points (+23.2 to +31.5) | +1.9 points (-0.7 to +4.5) | 251 / 136 | +24% |
| mid_on | +29.9 points (+25.9 to +33.9) | +1.0 points (-0.1 to +2.2) | 277 / 30 | -9% |
| fix_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| fix_on | +29.9 points (+25.9 to +33.9) | +0.6 points (-0.4 to +1.6) | 273 / 29 | -11% |

## Default path check: does the arm return what the baseline returns?

`main_repeat` is the baseline run a second time: it shows the run-to-run noise floor.

- `main_repeat` vs `main`: 13 of 736 result lists differ, 0 answerable questions change rank
- `prefix_on` vs `main`: 494 of 736 result lists differ, 387 answerable questions change rank
- `mid_on` vs `main`: 379 of 736 result lists differ, 307 answerable questions change rank
- `fix_off` vs `main`: 13 of 736 result lists differ, 0 answerable questions change rank
- `fix_on` vs `main`: 384 of 736 result lists differ, 302 answerable questions change rank

## Pooled over 8 synthetic banks (736 questions per arm)

| arm | Rank 1 | Top 3 | Top 5 | MRR | tokens per query |
|---|---|---|---|---|---|
| main | 24.3% | 71.9% | 79.5% | 0.481 | 114 |
| main_repeat | 24.3% | 71.9% | 79.5% | 0.481 | 114 |
| r0_on | 51.5% | 69.6% | 80.8% | 0.619 | 146 |
| r1_on | 53.9% | 75.4% | 79.8% | 0.648 | 102 |
| r2_on | 53.9% | 75.4% | 79.8% | 0.648 | 100 |
| r3_off | 24.3% | 71.9% | 79.5% | 0.481 | 114 |
| r3_on | 53.9% | 75.4% | 79.8% | 0.648 | 100 |
| r4_off | 24.3% | 71.9% | 79.5% | 0.481 | 114 |
| r4_on | 54.9% | 76.9% | 80.1% | 0.657 | 101 |
| r5_off | 24.3% | 71.9% | 79.5% | 0.481 | 114 |
| r5_on | 54.9% | 76.9% | 80.1% | 0.657 | 101 |

## By question class (Rank 1 / Top 5)

| arm | canonical (n=128) | persona (n=128) | fact (n=224) | chat (n=192) |
|---|---|---|---|---|
| main | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 82.8% |
| main_repeat | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 82.8% |
| r0_on | 86.7% / 94.5% | 43.0% / 56.2% | 80.4% / 92.9% | 0.0% / 74.0% |
| r1_on | 72.7% / 94.5% | 17.2% / 33.6% | 80.4% / 95.1% | 34.9% / 82.8% |
| r2_on | 72.7% / 94.5% | 17.2% / 31.2% | 80.4% / 95.1% | 34.9% / 84.4% |
| r3_off | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 82.8% |
| r3_on | 72.7% / 94.5% | 17.2% / 31.2% | 80.4% / 95.1% | 34.9% / 84.4% |
| r4_off | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 82.8% |
| r4_on | 78.9% / 94.5% | 17.2% / 32.8% | 80.4% / 95.1% | 34.4% / 84.4% |
| r5_off | 85.2% / 89.1% | 20.3% / 33.6% | 3.6% / 97.3% | 10.4% / 82.8% |
| r5_on | 78.9% / 94.5% | 17.2% / 32.8% | 80.4% / 95.1% | 34.4% / 84.4% |

## Unanswerable questions (nothing stored answers them): canonical rows shown in the top 5

| arm | questions | canonical row at Rank 1 | canonical rows shown (total) |
|---|---|---|---|
| main | 64 | 41 | 51 |
| main_repeat | 64 | 41 | 51 |
| r0_on | 64 | 43 | 100 |
| r1_on | 64 | 31 | 54 |
| r2_on | 64 | 31 | 51 |
| r3_off | 64 | 41 | 51 |
| r3_on | 64 | 31 | 51 |
| r4_off | 64 | 41 | 51 |
| r4_on | 64 | 34 | 51 |
| r5_off | 64 | 41 | 51 |
| r5_on | 64 | 34 | 51 |

## Per bank: Rank 1 / Top 5

| bank | main | main_repeat | r0_on | r1_on | r2_on | r3_off | r3_on | r4_off | r4_on | r5_off | r5_on |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seed1 | 25.0% / 84.5% | 25.0% / 84.5% | 51.2% / 82.1% | 53.6% / 81.0% | 53.6% / 81.0% | 25.0% / 84.5% | 53.6% / 81.0% | 25.0% / 84.5% | 53.6% / 81.0% | 25.0% / 84.5% | 53.6% / 81.0% |
| seed2 | 23.8% / 79.8% | 23.8% / 79.8% | 52.4% / 84.5% | 54.8% / 79.8% | 54.8% / 78.6% | 23.8% / 79.8% | 54.8% / 78.6% | 23.8% / 79.8% | 56.0% / 78.6% | 23.8% / 79.8% | 56.0% / 78.6% |
| seed3 | 26.2% / 83.3% | 26.2% / 83.3% | 54.8% / 78.6% | 60.7% / 83.3% | 60.7% / 83.3% | 26.2% / 83.3% | 60.7% / 83.3% | 26.2% / 83.3% | 61.9% / 84.5% | 26.2% / 83.3% | 61.9% / 84.5% |
| seed4 | 29.8% / 77.4% | 29.8% / 77.4% | 51.2% / 77.4% | 57.1% / 76.2% | 57.1% / 77.4% | 29.8% / 77.4% | 57.1% / 77.4% | 29.8% / 77.4% | 57.1% / 77.4% | 29.8% / 77.4% | 57.1% / 77.4% |
| seed5 | 22.6% / 72.6% | 22.6% / 72.6% | 51.2% / 76.2% | 51.2% / 76.2% | 51.2% / 76.2% | 22.6% / 72.6% | 51.2% / 76.2% | 22.6% / 72.6% | 52.4% / 76.2% | 22.6% / 72.6% | 52.4% / 76.2% |
| seed6 | 20.2% / 81.0% | 20.2% / 81.0% | 53.6% / 86.9% | 53.6% / 82.1% | 53.6% / 82.1% | 20.2% / 81.0% | 53.6% / 82.1% | 20.2% / 81.0% | 56.0% / 82.1% | 20.2% / 81.0% | 56.0% / 82.1% |
| seed7 | 23.8% / 79.8% | 23.8% / 79.8% | 52.4% / 81.0% | 54.8% / 81.0% | 54.8% / 81.0% | 23.8% / 79.8% | 54.8% / 81.0% | 23.8% / 79.8% | 54.8% / 82.1% | 23.8% / 79.8% | 54.8% / 82.1% |
| seed8 | 22.6% / 77.4% | 22.6% / 77.4% | 45.2% / 79.8% | 45.2% / 78.6% | 45.2% / 78.6% | 22.6% / 77.4% | 45.2% / 78.6% | 22.6% / 77.4% | 47.6% / 78.6% | 22.6% / 77.4% | 47.6% / 78.6% |

## Paired comparison against the baseline (answerable questions)

| arm | Rank 1 change (95% bootstrap interval) | Top 5 change | questions better / worse by rank | tokens change |
|---|---|---|---|---|
| main_repeat | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r0_on | +27.2 points (+23.2 to +31.5) | +1.3 points (-1.3 to +4.0) | 251 / 139 | +28% |
| r1_on | +29.6 points (+25.6 to +33.8) | +0.3 points (-1.0 to +1.8) | 269 / 35 | -10% |
| r2_on | +29.6 points (+25.6 to +33.8) | +0.3 points (-1.0 to +1.6) | 268 / 34 | -12% |
| r3_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r3_on | +29.6 points (+25.6 to +33.8) | +0.3 points (-1.0 to +1.6) | 268 / 34 | -12% |
| r4_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r4_on | +30.7 points (+26.8 to +34.7) | +0.6 points (-0.7 to +1.9) | 264 / 27 | -12% |
| r5_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r5_on | +30.7 points (+26.8 to +34.7) | +0.6 points (-0.7 to +1.9) | 264 / 27 | -12% |

## Default path check: does the arm return what the baseline returns?

`main_repeat` is the baseline run a second time: it shows the run-to-run noise floor.

- `main_repeat` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r0_on` vs `main`: 516 of 736 result lists differ, 390 answerable questions change rank
- `r1_on` vs `main`: 386 of 736 result lists differ, 304 answerable questions change rank
- `r2_on` vs `main`: 393 of 736 result lists differ, 302 answerable questions change rank
- `r3_off` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r3_on` vs `main`: 393 of 736 result lists differ, 302 answerable questions change rank
- `r4_off` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r4_on` vs `main`: 389 of 736 result lists differ, 291 answerable questions change rank
- `r5_off` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r5_on` vs `main`: 389 of 736 result lists differ, 291 answerable questions change rank

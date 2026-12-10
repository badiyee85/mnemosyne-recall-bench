<!-- Seeds 9 to 16 were built after the round-4 change was designed and were run once with the final round-4 code. The round-5 arms were added later: they change two review-finding paths that these banks do not exercise. Seeds 1 to 8 are in results_summary.md. -->
## Pooled over 8 synthetic banks (736 questions per arm)

| arm | Rank 1 | Top 3 | Top 5 | MRR | tokens per query |
|---|---|---|---|---|---|
| main | 24.1% | 71.1% | 78.3% | 0.475 | 111 |
| main_repeat | 24.1% | 71.1% | 78.3% | 0.475 | 111 |
| r3_on | 53.1% | 73.7% | 78.0% | 0.635 | 98 |
| r4_off | 24.1% | 71.1% | 78.3% | 0.475 | 111 |
| r4_on | 54.5% | 74.7% | 78.4% | 0.645 | 98 |
| r5_off | 24.1% | 71.1% | 78.3% | 0.475 | 111 |
| r5_on | 54.5% | 74.7% | 78.4% | 0.645 | 98 |

## By question class (Rank 1 / Top 5)

| arm | canonical (n=128) | persona (n=128) | fact (n=224) | chat (n=192) |
|---|---|---|---|---|
| main | 81.2% / 86.7% | 25.0% / 38.3% | 3.6% / 96.9% | 9.4% / 77.6% |
| main_repeat | 81.2% / 86.7% | 25.0% / 38.3% | 3.6% / 96.9% | 9.4% / 77.6% |
| r3_on | 75.0% / 90.6% | 21.1% / 35.2% | 81.2% / 94.2% | 27.1% / 79.2% |
| r4_off | 81.2% / 86.7% | 25.0% / 38.3% | 3.6% / 96.9% | 9.4% / 77.6% |
| r4_on | 82.0% / 90.6% | 21.1% / 37.5% | 81.2% / 94.2% | 27.1% / 79.2% |
| r5_off | 81.2% / 86.7% | 25.0% / 38.3% | 3.6% / 96.9% | 9.4% / 77.6% |
| r5_on | 82.0% / 90.6% | 21.1% / 37.5% | 81.2% / 94.2% | 27.1% / 79.2% |

## Unanswerable questions (nothing stored answers them): canonical rows shown in the top 5

| arm | questions | canonical row at Rank 1 | canonical rows shown (total) |
|---|---|---|---|
| main | 64 | 37 | 45 |
| main_repeat | 64 | 37 | 45 |
| r3_on | 64 | 29 | 43 |
| r4_off | 64 | 37 | 45 |
| r4_on | 64 | 30 | 44 |
| r5_off | 64 | 37 | 45 |
| r5_on | 64 | 30 | 44 |

## Per bank: Rank 1 / Top 5

| bank | main | main_repeat | r3_on | r4_off | r4_on | r5_off | r5_on |
|---|---|---|---|---|---|---|---|
| seed9 | 26.2% / 78.6% | 26.2% / 78.6% | 54.8% / 73.8% | 26.2% / 78.6% | 54.8% / 73.8% | 26.2% / 78.6% | 54.8% / 73.8% |
| seed10 | 21.4% / 79.8% | 21.4% / 79.8% | 54.8% / 77.4% | 21.4% / 79.8% | 54.8% / 78.6% | 21.4% / 79.8% | 54.8% / 78.6% |
| seed11 | 26.2% / 79.8% | 26.2% / 79.8% | 54.8% / 81.0% | 26.2% / 79.8% | 58.3% / 81.0% | 26.2% / 79.8% | 58.3% / 81.0% |
| seed12 | 27.4% / 76.2% | 27.4% / 76.2% | 53.6% / 76.2% | 27.4% / 76.2% | 57.1% / 76.2% | 27.4% / 76.2% | 57.1% / 76.2% |
| seed13 | 22.6% / 79.8% | 22.6% / 79.8% | 48.8% / 81.0% | 22.6% / 79.8% | 50.0% / 82.1% | 22.6% / 79.8% | 50.0% / 82.1% |
| seed14 | 21.4% / 76.2% | 21.4% / 76.2% | 51.2% / 75.0% | 21.4% / 76.2% | 51.2% / 75.0% | 21.4% / 76.2% | 51.2% / 75.0% |
| seed15 | 19.0% / 72.6% | 19.0% / 72.6% | 51.2% / 76.2% | 19.0% / 72.6% | 52.4% / 76.2% | 19.0% / 72.6% | 52.4% / 76.2% |
| seed16 | 28.6% / 83.3% | 28.6% / 83.3% | 56.0% / 83.3% | 28.6% / 83.3% | 57.1% / 84.5% | 28.6% / 83.3% | 57.1% / 84.5% |

## Paired comparison against the baseline (answerable questions)

| arm | Rank 1 change (95% bootstrap interval) | Top 5 change | questions better / worse by rank | tokens change |
|---|---|---|---|---|
| main_repeat | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r3_on | +29.0 points (+25.3 to +32.7) | -0.3 points (-1.6 to +1.0) | 247 / 27 | -12% |
| r4_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r4_on | +30.4 points (+26.8 to +34.1) | +0.1 points (-1.2 to +1.5) | 245 / 20 | -12% |
| r5_off | +0.0 points (+0.0 to +0.0) | +0.0 points (+0.0 to +0.0) | 0 / 0 | +0% |
| r5_on | +30.4 points (+26.8 to +34.1) | +0.1 points (-1.2 to +1.5) | 245 / 20 | -12% |

## Default path check: does the arm return what the baseline returns?

`main_repeat` is the baseline run a second time: it shows the run-to-run noise floor.

- `main_repeat` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r3_on` vs `main`: 382 of 736 result lists differ, 274 answerable questions change rank
- `r4_off` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r4_on` vs `main`: 378 of 736 result lists differ, 265 answerable questions change rank
- `r5_off` vs `main`: 0 of 736 result lists differ, 0 answerable questions change rank
- `r5_on` vs `main`: 378 of 736 result lists differ, 265 answerable questions change rank

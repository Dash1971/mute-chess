# Tempo v1 in Mute Chess · #460

**Pre-release replay.** With human timing enabled for every simulated seat, Tempo
reproduced much more of the variation in how long people think. It still flagged
less often than people overall, particularly at 1+0 and 2+1. The 5+3 sample
went the other way.

## Completed move times and clock expiry

Times in seconds. SD is the population standard deviation. P90 is the time by
which 90% of completed moves had been played. The last column counts games in
which either side ran out of time.

| Control | Source | Moves | Mean | SD | Median | P90 | Flagged |
|---|---|---:|---:|---:|---:|---:|---:|
| Bullet | Human | 18162 | 2.53 | 3.18 | 1.56 | 5.64 | 50.0% |
| Bullet | v4 | 457750 | 1.11 | 0.59 | 0.97 | 1.93 | 0.0% |
| Bullet | Tempo | 392310 | 2.66 | 3.24 | 1.61 | 5.97 | 35.1% |
| Blitz | Human | 27403 | 5.74 | 7.38 | 3.12 | 13.44 | 20.0% |
| Blitz | v4 | 687275 | 1.65 | 0.97 | 1.40 | 3.00 | 0.0% |
| Blitz | Tempo | 639566 | 5.92 | 7.75 | 3.22 | 13.89 | 16.5% |
| Rapid | Human | 17898 | 13.34 | 19.02 | 7.12 | 30.72 | 7.6% |
| Rapid | v4 | 448000 | 2.18 | 1.42 | 1.81 | 3.95 | 0.0% |
| Rapid | Tempo | 436841 | 13.18 | 19.71 | 6.77 | 31.08 | 4.9% |

| Clock | Human games | Human flags | v4 flags | Tempo flags |
|---|---:|---:|---:|---:|
| 1+0 | 96 | 54.2% | 0.0% | 34.5% |
| 1+1 | 104 | 49.0% | 0.0% | 41.4% |
| 2+1 | 96 | 46.9% | 0.0% | 28.8% |
| 3+0 | 96 | 27.1% | 0.0% | 13.5% |
| 3+2 | 96 | 22.9% | 0.0% | 22.3% |
| 5+0 | 96 | 16.7% | 0.0% | 9.1% |
| 5+2 | 55 | 14.5% | 0.0% | 15.1% |
| 5+3 | 96 | 16.7% | 0.0% | 21.7% |
| 10+0 | 96 | 9.4% | 0.0% | 6.5% |
| 10+5 | 96 | 8.3% | 0.0% | 3.9% |
| 15+10 | 96 | 5.2% | 0.0% | 4.4% |

## Where the time goes

Each cell reads **human / v4 / Tempo** in seconds. Rows through low clock show
mean time per completed move. The last three show mean time left after that
player's move, including any increment. Only players reaching that move count.

| Slice | Bullet | Blitz | Rapid |
|---|---:|---:|---:|
| Opening | 1.68 / 1.15 / 1.74 | 3.97 / 1.65 / 3.83 | 10.28 / 2.18 / 10.20 |
| Middlegame | 3.28 / 1.11 / 3.39 | 7.38 / 1.65 / 7.62 | 16.81 / 2.18 / 16.93 |
| Endgame | 1.68 / 1.04 / 1.88 | 3.53 / 1.64 / 3.85 | 8.93 / 2.18 / 7.71 |
| Forced | 1.50 / 1.07 / 1.99 | 3.09 / 1.65 / 4.18 | 5.74 / 2.17 / 9.13 |
| Low uncertainty | 1.69 / 1.10 / 1.79 | 3.42 / 1.65 / 3.76 | 7.58 / 2.18 / 7.85 |
| Medium uncertainty | 2.68 / 1.11 / 2.77 | 6.11 / 1.65 / 6.23 | 14.46 / 2.18 / 13.99 |
| High uncertainty | 3.87 / 1.12 / 4.01 | 9.52 / 1.64 / 9.42 | 20.42 / 2.18 / 20.33 |
| Ample clock | 2.62 / 1.12 / 2.59 | 5.89 / 1.65 / 5.86 | 13.40 / 2.18 / 13.02 |
| Short clock | 2.52 / 0.79 / 3.05 | 5.77 / 1.70 / 6.77 | 14.94 / — / 15.68 |
| Low clock | 1.14 / — / 1.46 | 2.37 / 0.43 / 2.81 | 5.73 / — / 6.84 |
| After move 10 | 70.81 / 75.48 / 70.20 | 222.73 / 243.42 / 223.94 | 650.84 / 723.33 / 650.89 |
| After move 16 | 55.03 / 72.55 / 54.81 | 187.13 / 240.96 / 188.40 | 572.62 / 738.31 / 575.60 |
| After move 26 | 30.27 / 68.58 / 29.75 | 123.13 / 238.45 / 121.57 | 434.01 / 752.89 / 446.47 |

The first ten moves per player are the opening. Later positions with at most
eight material units are endgames (queen 4, rook 2, minor 1 across both sides).
Single replies are forced. Other positions split at 0.9 and 2.1 nats of legal
policy entropy. Low clock is below 5% of the estimated duration (base plus
40 increments), short is 5% to below 32.5%, ample is the rest.

## Speed

Mean completed seconds per move by **assigned** speed, **v4 / Tempo**.
Humans have no assigned personality.

| Speed | Bullet | Blitz | Rapid |
|---|---:|---:|---:|
| Very Fast | 0.62 / 2.26 | 0.84 / 4.87 | 1.07 / 9.10 |
| Fast | 0.87 / 2.49 | 1.21 / 5.44 | 1.57 / 11.30 |
| Normal | 1.14 / 2.63 | 1.66 / 5.86 | 2.17 / 12.84 |
| Slow | 1.37 / 2.80 | 2.08 / 6.32 | 2.75 / 14.67 |
| Very Slow | 1.56 / 3.16 | 2.45 / 7.23 | 3.34 / 18.20 |

For a common measure of **observed** speed, group surviving players at move 16
by cumulative seconds spent, using each control's human 20th, 40th, 60th and
80th percentiles. Ties stay in the faster group. These descriptive bins use the
same sample. A dash indicates an empty group. Entries are the percentage of
those **players** who later flagged, **human / v4 / Tempo**. Faster v4 play can
leave few or no observations in slow groups.

| Observed pace | Bullet | Blitz | Rapid |
|---|---:|---:|---:|
| Very Fast | 14.0 / 0.0 / 5.3 | 1.9 / 0.0 / 1.5 | 2.0 / 0.0 / 0.3 |
| Fast | 20.0 / 0.0 / 8.2 | 5.3 / 0.0 / 3.6 | 0.0 / 0.0 / 0.4 |
| Normal | 18.9 / 0.0 / 13.1 | 13.7 / 0.0 / 6.5 | 4.1 / — / 1.3 |
| Slow | 27.9 / 0.0 / 21.1 | 12.1 / 0.0 / 10.6 | 3.0 / — / 2.0 |
| Very Slow | 50.9 / 0.0 / 46.3 | 23.6 / — / 30.5 | 11.3 / — / 10.9 |

## Method and limits

- Replay the [1,023 published evaluation lines](https://github.com/Dash1971/open-human-timing/blob/a46bbb13553588ed773b95ad7753d95ec8152a51/study/tempo/evaluation.jsonl)
  in file order. Use the first two recorded centisecond clocks. Charge humans
  the nonnegative change since their previous move plus increment. Count
  `outoftime` only. The final unplayed turn appears only on those lines.
- For each game try all 25 ordered pairs, White outer loop, from Very Fast
  through Very Slow. That gives 25,575 simulated games per policy. Follow the
  recorded positions and uncertainty until the first expiry or end of the
  recorded line. Flag before crediting increment. Exclude the two free opening
  plies and incomplete turns from move statistics. Use 125 ms to poll, 120 ms
  for the worker and 50 ms to submit each turn. Apply the adapter's own waiting
  rules to both versions. This isolates timing on fixed game lines. Live
  matchups, variable queue delays and games continuing past the recorded line
  can give different results.
- For Tempo use the first 32 hex characters of SHA-256 of
  `460:game:white:black:side` with zero-based indices (White side 0).
  For v4 feed `targetTimeForPolicy` successive unsigned 32-bit values from
  `x = 1664525*x + 1013904223` modulo 2³², starting at 460 and dividing each
  updated value by 2³². v4 here uses timed seats throughout, so its old
  instant-play cohort cannot artificially widen the gap.
- This is an adapter comparison with one seed per pairing. The
  [published research](https://mobilemaia.org/research/tempo/) uses its own
  latency assumptions and draws. The shared vector test checks exact parity.

## Cost and live checks

A sequential CPU run on the 79M worker alternated the call order across 36
positions (12%, 51% and 86% of lines, both history modes). At a fixed move
seed, temperature 0.95 and top-p 0.9, all 36 moves matched. Median total
process CPU was 175.7 ms without timing features and 178.9 ms with them. The
difference includes run-to-run variation. Isolating feature extraction on the
saved legal logits took 11.2 µs per call (median of seven batches of 10,800).
The Node plan including seeded draws took 16.7 µs per turn (median of five
30,000-call batches after warmup). Neither microbenchmark measures queue
latency or maximum concurrent capacity.

Guest games at 1+0, 5+0 and 10+5 each completed four replies and a resignation.
All three snapshots had human timing enabled. In 5+0 the last target was
5,297 ms and the observed round trip was 5,351 ms. Bullet drew zero added
time for all four early replies. Background and Arena coverage used automated
policy tests, without running public games.

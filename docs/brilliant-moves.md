# How moves get their marks

Mute Chess and Mobile Maia share this classifier contract: **En Croissant
v0.15.0** supplies `??`, `?`, `?!`, `!` and `!?`; **Open Brilly Finder**
(Mute Exchange) alone decides `!!`. Book is an opening-table label.

A mark describes the recorded engine evidence, not a permanent truth about a
move. A deeper review can change it. Maia's move probabilities are separate:
a popular human move can be bad, and a strong move can be hard for humans to find.

## Inputs and exact rules

Review asks Stockfish for its best two lines (**MultiPV 2**) at each position.
It uses complete lines at the same depth, in a fresh isolated forward review
session. Fast requests depth 12 / 500 ms per position; Balanced 14 / 1,000 ms;
Thorough 16 / 1,500 ms. The time limit can stop a search before its target depth.
A position with only one legal move has only one line; terminal positions use
their terminal score. There is no additional confirmation pass for `!` or `!!`.

Scores are expressed from the **player making the move's** perspective. A
positive score favors that player, including when that player is Black.
Centipawn scores are clamped to −1,000…+1,000. Mate scores become ±1,000 first;
they do not bypass the conversion below or become literal 0%/100%.

```text
W(cp) = 50 + 50 × (2 / (1 + exp(−0.00368208 × cp)) − 1)
loss = W(best score before the move) − W(best score after the move)
gap = W(best score before) − W(second-best score before)
improvement = W(best score before) − W(best score one position earlier)
```

The earlier-position score is converted to the same mover's perspective; if
there is no earlier position, it is zero. These percentages are the classifier's
win-chance transform, not Maia probabilities. Even ±1,000 becomes about
97.54% / 2.46%, rather than certainty.

En Croissant checks these conditions in order:

| Mark | Exact rule |
| --- | --- |
| `??` Blunder | Loss **> 20** percentage points. |
| `?` Mistake | Otherwise, loss **> 10** points. |
| `?!` Inaccuracy | Otherwise, loss **> 5** points. |
| `!` Good | Otherwise, played move is the top line, gap **> 10**, no EC sacrifice, improvement **> 5**. |
| `!?` Interesting, sacrifice route | Otherwise, an EC sacrifice outside the clear-best branch, with after-score **> −200 cp**. |
| No mark | None of these conditions qualifies. Simply playing the best move is insufficient. |

All inequalities are strict. At exactly 20 points of loss the result is `?`;
at exactly 10 it is `?!`; at exactly 5 it enters the remaining rules. The
gap and sacrifice branches require two available lines.

**What EC calls a sacrifice:** it compares a material search before and after
the move. Each search tries every legal first move, then capture-only
continuations (including en passant and promotion capture credit). Values are
pawn 90, knight/bishop 300, rook 500 and queen 1,000. It qualifies when
`material(before) > −material(after) + 100`, provided the resulting position is
not terminal. This is the unchanged EC test; it can recognize foregone material
rather than an immediately capturable non-pawn piece.

**Who decides Brilliant:** Open Brilly Finder runs on every move, even when EC
would call it an error. A candidate leaves a knight, bishop, rook or queen
legally capturable for a static-exchange gain of at least two points. Its
published tree model uses board facts and the existing engine lines; it adds no
engine searches or external requests. It awards `!!` when its score reaches
**0.8193002847777424**. Its score is a model decision value, not a displayed
probability of winning.

If OBF awards, `!!` replaces the EC result. Otherwise the EC result stands,
**except an EC `!!` becomes `!?`**. EC's `!!` branch requires a sacrifice,
the top move and gap > 10, after passing its loss checks. This fallback has no
additional −200 cp gate. There are no other piece-offer filters, v4/v5 policies,
or deeper-search confirmation rules.

## Illustrated examples

These are legal positions and moves from the checked-in reference games.
The numbers below are **saved Stockfish 18 evidence**, not fresh Stockfish 19
browser or Android searches. They illustrate the calculation, not a guarantee
that today's engine will give the same mark. Diagrams show the position
**before** the arrowed move, with White at the bottom.
[Recorded inputs and full-precision calculations](move-marks/examples.json)
include FENs, lines and Open Brilly Finder results.

### ?? — Bxd7+

![Position before Bxd7+; arrow b5–d7](move-marks/blunder.svg)

Loss exceeds 20 points, so EC calls this a blunder; OBF does not award.

Before **+560 cp** (88.72%), after **+213 cp** (68.66%): loss **20.05 points**. Evidence: `stockfish18-fast.json/opera-1858/29`.

### ? — Bg5

![Position before Bg5; arrow f4–g5](move-marks/mistake.svg)

Loss exceeds 10 but not 20 points, so the mark is a mistake.

Before **+23 cp** (52.12%), after **-118 cp** (39.31%): loss **12.81 points**. Evidence: `stockfish18-fast.json/byrne-fischer-1956/21`.

### ?! — Nbd7

![Position before Nbd7; arrow b8–d7](move-marks/inaccuracy.svg)

Loss exceeds 5 but not 10 points, so the mark is an inaccuracy.

Before **-9 cp** (49.17%), after **-80 cp** (42.69%): loss **6.48 points**. Evidence: `stockfish18-fast.json/byrne-fischer-1956/16`.

### ! — Bxc4+

![Position before Bxc4+; arrow e6–c4](move-marks/good.svg)

This is the top move, not an EC sacrifice. Gap and improvement both clear their strict thresholds.

Before **+348 cp** (78.27%), after **+428 cp** (82.86%): loss **-4.59 points**. Second line **-331 cp**, gap **55.45 points**; earlier-position score **+200 cp**, improvement **10.65 points**. Evidence: `stockfish18-fast.json/byrne-fischer-1956/36`.

### !! — Ne5

![Position before Ne5; arrow f3–e5](move-marks/brilliant.svg)

The knight move leaves the queen on d1 offered to the bishop on g4 (Legal’s Mate). OBF finds a real offer and scores it **0.9160060725**, above its cutoff. EC gives no mark here; OBF awards Brilliant independently.

Before **+246 cp** (71.21%), after **+288 cp** (74.28%): loss **-3.06 points**. Second line **+164 cp**, gap **6.56 points**; earlier-position score **+246 cp**, improvement **0.00 points**. Evidence: `brilliant-v8.json/owner:tjxdTRho:11`.

### !? — Bc4 (EC sacrifice)

![Position before Bc4; arrow f1–c4](move-marks/interesting-sacrifice.svg)

EC’s material test recognizes a sacrifice. The gap is too small for the clear-best branch, and the after-score is above −200 cp. OBF finds no qualifying non-pawn offer; the EC Interesting mark remains.

Before **-190 cp** (33.19%), after **-139 cp** (37.48%): loss **-4.29 points**. Second line **-246 cp**, gap **4.40 points**; earlier-position score **-205 cp**, improvement **1.21 points**. Evidence: `stockfish18-fast.json/byrne-fischer-1956/29`.

### !? — Ne2+ (EC Brilliant fallback)

![Position before Ne2+; arrow c3–e2](move-marks/interesting-fallback.svg)

EC sees a sacrifice, the top move and a gap above 10, so its original result is Brilliant. OBF finds no qualifying offer and declines. The shared result is Interesting: this is the second route to `!?`.

Before **+429 cp** (82.91%), after **+435 cp** (83.23%): loss **-0.31 points**. Second line **+57 cp**, gap **27.69 points**; earlier-position score **+428 cp**, improvement **0.05 points**. Evidence: `stockfish18-fast.json/byrne-fischer-1956/38`.

### Book — e4

![Position before e4; arrow e2–e4](move-marks/book.svg)

In `1. e4 e5 2. Nf3 Nc6 3. Nc3 Nf6 4. Bc4 Nxe4 5. Nxe4 d5`, the last named opening position is after `5...d5`. Every move through it, including the illustrated `1.e4` and unnamed intermediate positions, is Book. No engine-score threshold creates this label.

## Book, imported marks and limits

Book takes display precedence through the last named-opening position on the
reviewed mainline, for both players. It is recomputed when that line changes;
it is not a quality claim or a new PGN annotation. If the opening table is
unavailable, ordinary classification can still finish without Book.

Imported PGN marks are preserved. Full review does not replace an imported
quality mark; Book can take display precedence while the original annotation
still round-trips in PGN. Book itself is never exported as a NAG. Older computed
badge versions remain recognized as computed data, rather than being mistaken
for a user's imported annotation.

The browser and Android use different Stockfish builds. Search time, hardware,
engine build and review quality can change the scores and therefore the marks,
even with identical rules. The OBF model was trained on Stockfish 18 evidence;
its published results are not a guarantee for every engine or player. The
recorded Greek Gift `12...Bxh2+` remains a disclosed miss (score about 0.59).
None of this changes clocks, ratings, analysis arrows, native accuracy or ACPL.

## Sources

- [En Croissant v0.15.0 scoring rules](https://github.com/Dash1971/en-croissant/blob/6f2d2628f0fbe11cb62a7dd2f9c102bb52907d53/src/utils/score.ts)
  and [capture-only material search](https://github.com/Dash1971/en-croissant/blob/6f2d2628f0fbe11cb62a7dd2f9c102bb52907d53/src-tauri/src/chess.rs).
- [Open Brilly Finder: illustrated research report](https://github.com/Dash1971/open-brilly-finder/blob/main/studies/brilliant-exchange-2026-11-22/REPORT.md).
  Shipped model SHA-256: `992a792a646b11e612486c4fe26796fc38ee47f395f2220b00d26db65ba1e27d`.
- [Mute shared-classifier issue #444](https://github.com/Dash1971/mute-chess/issues/444)
  and [Mobile Maia Preview issue #431](https://github.com/Dash1971/maia-chess-android-preview/issues/431)
  track implementation of this shared contract. This page documents that target;
  the linked PRs and releases determine when each app ships it.
- The static diagrams reuse Colin M. L. Burnett's chess pieces from Lichess's
  `public/piece/cburnett` assets, under GPL-2.0-or-later (see Lichess’s `COPYING.md`). They are FEN-derived
  documentation diagrams, not screenshots of application overlays.

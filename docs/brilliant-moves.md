# Brilliant moves: Mute Exchange

**Mute Exchange** decides the `!!` badge in Mute Chess. It asks one chess
question and then lets a trained model answer the rest:

1. **Is a piece really on offer?** After the move, can the opponent capture a
   knight, bishop, rook or queen and come out at least two points ahead on that
   square? About 12% of moves pass. In our data this simple test covers
   8,290 of 8,295 Chess.com Brilliants.
2. **Would Chess.com call it Brilliant?** A model trained on Chess.com's own
   Game Review labels scores the candidate from board facts and the engine
   lines the review already has.

It runs locally in the analysis worker as ordinary JavaScript. It adds no
Stockfish searches, calls no service and does not learn during play.
**Mobile Maia keeps its existing En Croissant classifier.**

This is our open implementation, not Chess.com's unpublished formula.
No human manual testing is claimed.

## Book moves

The [December 6 verified release](records/release-2026-12-06.md) includes Book review.

Full review labels every move through the last named-opening position **Book**,
for both colors. It uses the same Lichess opening table as the board's opening
name, with the same position normalization. An intermediate position need not
have its own entry: in
`1. e4 e5 2. Nf3 Nc6 3. Nc3 Nf6 4. Bc4 Nxe4 5. Nxe4 d5`, the named position
at `5...d5` makes both `4...Nxe4` and `5.Nxe4` Book.

Book replaces other move grades in the review display, with a book icon beside
the move and on the board, and a translated label in the selected move's details.
It is also announced in the nonvisual interface. The classifier summary includes
Book directly below Brilliant, with a separate count for each player. Clicking a
count advances through that player's Book moves and wraps to the first; zero
counts are disabled. The icon shares the other symbols' alignment, and there is
no extra summary footer. Book moves are excluded from other grade counts and
their navigation. Later moves retain their normal grades.
There is no new setting. Engine scores, graph, accuracy and centipawn loss stay
unchanged; evidence from opening positions is retained for grading later moves.

Book is derived from the complete reviewed mainline, so edits, imports and
clearing review cannot leave a label attached to a different line or variation.
The existing opening-table download is shared and failed downloads can retry.
If it is unavailable, move classification still completes normally without Book;
opening metadata is optional, not a prerequisite for ordinary grades.
Fresh review withholds computed grades on Book moves. Imported annotations remain
stored and round-trip in annotated PGN, even when Book takes precedence in the
review display. Book itself has no PGN annotation and is never exported as a NAG.

This is an opening-table rule, not a claim to reproduce all of Chess.com's Book
labels. It addresses known opening-sacrifice false positives without changing
the Mute Exchange model or its published historical scores. See
[issue #433](https://github.com/Dash1971/mute-chess/issues/433) and the
[component previews](screenshots/book433/README.md).

## What the tests show

The test set is **337 Witty_Alien games** from the published 1,000-game test
that were re-reviewed on Chess.com on November 22, 2026. None of that account's
moves in those games were used to fit the model.

Both rows use the same engine output: the **Stockfish 19 1MB Fast review
snapshots** archived by the Mute Selective study for these games. Mute Exchange
was run through the native worker's `classify()` on those saved windows.

| Classifier | Brilliants found (of 416) | False vs gallery | False by Chess.com's review today as well |
| --- | ---: | ---: | ---: |
| Mute Selective (v5) | 259 (62.3%) | 15 | 12 |
| **Mute Exchange (v8, selected cutoff)** | **300 (72.1%)** | **19** | **12** |
| Mute Exchange, strict cutoff | 261 (62.7%) | 10 | 5 |

"False vs gallery" counts awards on moves missing from the captured Brilliant
gallery. The gallery is slightly stale: Chess.com's review of the same games
today awards 440 Brilliants, including 28 that are not in the gallery. The last
column counts awards that neither reference accepts.

**The Mute Selective study's own protocol.** A Mute Exchange model trained on
the six development accounts alone, with no Witty_Alien move of any kind, scored
on all 1,000 games with the same native evidence:

| 1,000 games, 1,234 gallery Brilliants | Found | False vs gallery |
| --- | ---: | ---: |
| Mute Selective (v5) | 774 (62.7%) | 38 |
| Mute Exchange, six-account model, medium cutoff | 876 (71.0%) | 58 |
| Mute Exchange, six-account model, held to 38 false | 820 (66.5%) | 38 |

That model is a research check, not the shipped one. The shipped model also
learned from Witty_Alien games outside the 337.

The owner's two reference sacrifices, both awarded Brilliant by Chess.com when
reviewed there:

| Move | Mute Selective | Mute Exchange |
| --- | --- | --- |
| Legal's Mate queen offer, 6.Ne5 | `!` | **`!!`** (score 0.92) |
| Greek Gift, 12...Bxh2+ | `!?` | not awarded (score 0.59, cutoff 0.82) |

Those two scores use research Stockfish 18 evidence; the owner's games have no
archived native review. The Greek Gift is a disclosed miss. The mover was
already a piece ahead, and among the titled-player accounts the model learned
from, Chess.com rarely awards Brilliant in that situation. Chess.com says it is
more generous at lower ratings; this training data cannot teach that.

[Compact result record](../analysis/data/brilliants-exchange-2026-11-22.json) ·
[published study](https://github.com/Dash1971/open-brilly-finder/tree/main/studies/brilliant-exchange-2026-11-22)

### What has and has not been validated

- **Validated on saved native evidence.** The app's `classify()` with the v8
  policy was run over the archived Stockfish 19 Fast windows for all 31,657
  scored moves of the 1,000-game sample: no errors, and every `!!` decision
  equal to the Python reference.
- **Not validated with fresh searches or in a browser.** No new Stockfish 19
  searches were run and no browser session was tested.
- **Trained on a different engine.** The model was fitted on Stockfish 18
  evidence (fixed 200,000-node searches read back at depth 12, two root lines).
  It has never seen Stockfish 19 evidence in training. On the 337 games its
  native and research-evidence scores correlate at 0.975 and share 289 awards.
- The test account is a titled player and every training account is rated 2400+.
- The features were designed with aggregate statistics that included the test
  account, and other Witty_Alien games are in the shipped model's training set.

## Exact classifier

The native module is `ui/analyse/src/noSweatBrilliantExchange.ts`, with weights
in `noSweatBrilliantExchangeModel.json`, carried by the
[native source](https://github.com/Dash1971/lila/tree/main/ui/analyse/src). The worker selects
`mute-brilliant-v8`.

**Candidate test.** Exchanges are evaluated with fully legal captures on one
square, least valuable attacker first, either side free to stop. Piece values
are pawn 1, knight 3, bishop 3, rook 5, queen 9. A move is a candidate when the
opponent's best such capture of a non-pawn piece gains 2 or more.

**Model.** 400 gradient-boosted trees (scikit-learn
`HistGradientBoostingClassifier`, at most 31 leaves, learning rate 0.05) over
**91 features**. The score is `sigmoid(baseline + sum of leaf values)`. A
candidate is Brilliant at **score >= 0.8193**, the cutoff that gave 95.3%
precision in grouped cross-validation on the training games. Model SHA-256:
`992a792a646b11e612486c4fe26796fc38ee47f395f2220b00d26db65ba1e27d`.

**Features**, all computed from the three-position review window:

- The offer: which piece, how much, whether it is the piece that moved, what
  the move captured, whether other moves kept material.
- Acceptance: what the mover can win straight back if the piece is taken,
  whether that was already threatened, whether acceptance allows mate in one.
- Capture-only material search to depths 2, 4, 6 and 10.
- History: whether the same piece was already on offer one move earlier, and
  what the opponent's last move did to it.
- Engine: the two root lines before the move and the best line after it, as
  centipawns from the mover's side (mates beyond +-9000), win-chance loss, and
  whether the engine's reply takes the piece.

No player identity, rating, game ID or Chess.com label is a runtime input.

**Decision.** Mute Exchange decides from the completed current window alone. It
does not require the previous iteration to agree and uses no confirmation
searches. On the 337-game test with native evidence, also requiring the
previous iteration costs 5 Brilliants and removes 2 false awards (295 and 17). It may award a move that the same engine
lines would mark as an inaccuracy: on research evidence, gating on that removed
28 awards on the test, 26 of them genuine, because Chess.com's engine often
prefers a different move from ours.

When the model does not award `!!`, En Croissant annotations keep their meaning
and their confirmation rules, exactly as under v5. Accuracy and centipawn loss
are unchanged. Computed badges carry `mute-chess-brilliant-v8` provenance, which
conflict protection recognizes alongside v1-v7.

**Parity.** The TypeScript module reproduces the Python reference exactly on
4,000 candidate positions (all 91 features, score within 1e-9). 123 of those
cases, including the owner examples, are checked in as
`ui/analyse/tests/fixtures/noSweat/brilliant-v8.json`.

**Provenance.** The chess logic is original to this project. The model was
trained on labels from Chess.com Game Review and the public Brilliant
galleries; games and labels are published in Open Brilly Finder. Authored with
Anthropic Claude assistance.

---

## Previous classifier: Mute Selective (v5)

The remainder of this page records the classifier that Mute Exchange replaced.
Its code and model remain in the native fork as the `mute-brilliant-v5` policy.

For **Mute Selective**, we trained a small model on chess moves labeled by
Chess.com and combined it with basic soundness and legal-piece-offer checks.
The updated forest recognizes more reference Brilliants and gives fewer wrong
awards than the older forest on the fresh-account test below.
**Mobile Maia keeps its existing En Croissant classifier.**

The browser downloads the model with the analysis JavaScript and runs it locally
in a background worker. Stockfish provides evaluations; the model uses those and
facts about the position to decide whether to award Brilliant. This decision-tree
model runs in ordinary JavaScript, without ONNX, a GPU requirement, ChatGPT or a
remote classification service. It does not learn during play. Both the trained
model and the code used to train it are openly published.

En Croissant decides its Brilliant badge using rules written by its developers.
Mute Selective uses basic chess checks plus patterns learned from Chess.com’s
labeled examples. Both still rely on engine analysis.

This is our open implementation, not Chess.com's unpublished formula.
No human manual testing is claimed.

### What the tests show

The frozen **128-tree model at 0.83 with PR285 complete-window confirmation**
was tested on 1,000 games from Witty_Alien using the site's **Stockfish 19 1MB
engine and Fast full-game review**. No moves from that account were used to train
the model or tune its cutoff.

| Version | Brilliants recognized | Wrong Brilliant awards |
| --- | ---: | ---: |
| Existing production | 721 / 1,234 | 57 / 30,423 |
| Older model + PR285 | 725 / 1,234 | 58 / 30,423 |
| **New Selective + PR285** | **774 / 1,234** | **38 / 30,423** |

Recognition is **62.7%**; false-positive rate is **0.125%**, using all 30,423
primary account-own gallery-negative moves as its denominator. Compared with the
older model on the same confirmation path, the update gains 95 genuine awards
and loses 46, while removing 27 wrong awards and adding 7: **net +49 genuine and
20 fewer wrong awards**. It still misses 460 reference Brilliants.

The test keeps complete games for scheduling and scores only the studied
account's moves. One positive before-position overlapping earlier research was
excluded from all three primary totals. Labels come from the complete captured
gallery and official PGNs: 496 have independent rendered-board/arrow checks;
739 have gallery-link, UUID/ply, mover and legal-PGN identity checks. The latter
are not independently board-verified. Gallery absence is the agreed negative
reference within these represented games. The fixed ranking was expanded from
200 to 1,000 games after partial results, without changing models or cutoffs.

See [native review validation](records/brilliant-native-review-validation.md),
[compact result counts](../analysis/data/brilliants-selective-fast-2026-11-06.json)
and the [published experiment](https://github.com/Dash1971/open-brilly-finder/blob/main/studies/brilliant-selective-2026-11-06/REPORT.md).
These are automated native replays, not a browser interaction test across every
device. The sample does not establish beginner behavior, population precision,
ordinary-game badge frequency or results for Balanced, Thorough or other engines.

### Historical 64-tree model and En Croissant comparison

The earlier 64-tree model recognized 108/200 Brilliants with 3/200 wrong awards
on a 400-move native SF19 Fast test. On the separate saved SF18 / 300,000-node
research inputs, it recognized 112/200 with 3/200 wrong awards, versus En
Croissant's 53/200 with 3/200. These are historical results for that earlier
model, not independent validation of the new forest. En Croissant was not
measured on the Witty_Alien sample. The [historical report](https://github.com/Dash1971/mute-chess-research/blob/main/studies/brilliant-moves/REPORT.md)
preserves the comparison and illustrated examples.

The older model missed the illustrated Bg2; the new forest recovers it on its
archived SF18 fixture. Both still withhold Brilliant on the personal Legal's
Mate and Greek Gift examples in the Fast diagnostic: Ne5 remains `!` and Bxh2+
remains `!?`. Those two examples are separate from the statistical test. The
Greek Gift has no confirmed Chess.com label in this study.

### Further improvement

The updated forest was trained on 6,293 labeled development moves with improved
tree settings and the same position features and hard chess checks. More
generous alternatives found more Brilliants but gave too many wrong awards for
the preferred tradeoff. Prioritize broader coverage while keeping wrong awards
low. Keep this fresh test separate from training, and test future changes on new
games rather than tuning against these labels.

### Exact frozen classifier

The [published selective study](https://github.com/Dash1971/open-brilly-finder/tree/main/studies/brilliant-selective-2026-11-06/)
provides the frozen model, training procedure and validation evidence. The native adapter is
`ui/analyse/src/noSweatBrilliantForest.ts`, with static weights in
`noSweatBrilliantForestModel.json`, carried by the
[native source](https://github.com/Dash1971/lila/tree/main/ui/analyse/src). The worker selected v5 until Mute Exchange replaced it.
The internal v4 reference branch is not exposed as a review-mode choice.

The forest has **128 trees and 75 semantic features**, plus a missingness indicator
for each feature. Each tree returns its unweighted positive fraction at the
selected leaf; the classifier averages those fractions. The result is a model
score, not a calibrated probability. Both the current and corroborating engine
windows must each score **at least 0.83** and satisfy these hard gates:

1. At least two complete, distinct candidate roots before the move.
2. A raw legal piece offer after the played move.
3. At most **5 percentage points** lost relative to the best before-score under
   `W(cp) = 100 / (1 + exp(-0.00368208 * cp))`.
4. The after-score is at least **−100 cp**, from the mover's perspective.
5. Complete-window confidence, including nonempty matching quality metadata.

The model SHA-256 is
`1a7150fbe52f440922d94d3ae2af337383d63f370b52d0379aeee22d581d056c`.
Its trees have maximum depth 12, minimum two distinct cases per leaf and 24
candidate features per split. Missing numeric values route left. The cutoff is
a fixed decision threshold, not an 83% probability of a correct badge.

Mate scores use the reference's signed normalization. The played move need not
be the first or uniquely best root. The raw offer test considers mover-owned
non-pawn, non-king pieces and legal captures followed by optimal same-square
recaptures, with either side allowed to stop. A profitable acceptance must exceed
`max(0, moverMaterial(after) - moverMaterial(before)) + 100`. This credits immediate
captures and promotions rather than mistaking their proceeds for a sacrifice.
Material values are pawn 90, knight/bishop 300, rook 500 and queen 1,000.

The EC material heuristic, mating replies, phase-aware safe alternatives,
checked continuations, attribution, avoidability, physical refunds and prior
engine context are **predictors, not additional hard vetoes**. V5 is not the old
EC-material gate followed by a model. No player identity, game ID, move lookup,
Chess.com label, rating whitelist or Maia likelihood is a runtime predictor.

The feature-specific probes retain the frozen reference's bounds: attribution,
avoidability and stalemate checks use bounded legal proofs; the physical probe
examines three plies of captures/promotions, including legal check evasions,
within 10,000 nodes and 250 ms. Unknown results remain explicitly missing rather
than being invented. Native numeric inputs reject NaN and infinity.

The native adapter adds one conservative safeguard beyond the frozen research
reference: **an incomplete physical probe prevents both provisional and final
Brilliant awards**. No physical timeout was observed in either the 1,048-case parity
replay or the additional 200-case parity check, so this guard changes none of
those recorded decisions. It addresses an unrepresented
missingness condition on slower devices; it is not a claim of calibrated behavior
under timeouts. Other optional unknowns, including avoidability unknowns seen in
training, retain the frozen model's handling.

### Confirmation, fallback and native behavior

The classifier evaluates the current and previous complete engine iterations.
An independent confirmation can replace the second window while leaving the
first unchanged. Its metadata must match, its completed depth must not be lower,
and terminal evidence must be preserved. A contradictory or incomplete window
withholds the standout award. Ordinary EC `!` retains its preceding-position
confirmation requirements.

Full review retains its existing six-search confirmation allowance. Fast targets
depth 12 / 500 ms per position, Balanced 14 / 1,000 ms, and Thorough 16 / 1,500 ms.
Only unsupported standout candidates consume that allowance, targeting two more
depths with the selected mode's time cap. Confirmation searches the same available
prior/before/after window as the initial decision: three positions, or two when
there is no preceding position. The six-search ceiling remains unchanged, so two
three-position confirmations can exhaust it. The forest itself adds no Stockfish
searches or roots. Its legal/material work runs in the cancellable classification worker;
worker failure, cancellation or the existing 10-second watchdog publishes no
result. Results are checked again before committing glyphs.

The legacy additive verifier supplies only two board positions, so prior history
and prior engine features are honestly missing. Full review supplies the available
three-position context to both the initial decision and any additional confirmation.
The additive path remains different from full review. Neither path is equivalent
to the saved fixed-budget SF18 research evidence merely because its source matches.

When the forest does not award `!!`, ordinary EC annotations retain their normal
meaning and confirmation. Sacrifice-derived `!!`/`!?` is cleared if there is no
raw legal piece offer; an EC `!!` otherwise falls back to `!?` when its sacrifice
and score permit it. The original EC policy and reference functions remain
available unchanged. Accuracy and centipawn loss calculations are unchanged.

Computed v5 badges carry `mute-chess-brilliant-v5` provenance. Imported PGN
judgments remain authoritative, and computed provenance versions v1–v5 are
recognized by conflict protection. Native evaluations, analysis-tree ownership,
clocks and outcomes are unchanged. Explicit fresh review may replace computed
judgments; there is no historical batch or silent rewrite of saved badges.

### Historical implementation parity and current limits

The [versioned validation record](../analysis/data/brilliants-v5-validation.json)
pins the original 64-tree model, native source and maintained patch, with its historical check results. The new model and fresh-account counts are pinned separately in the [selective Fast record](../analysis/data/brilliants-selective-fast-2026-11-06.json).

For the original model, the TypeScript feature adapter and integrated classifier were replayed against
all **848 development + 200 fresh cases** using their exact saved engine inputs:
no categorical/missingness, model-decision or integrated Brilliant differences
were found; floating differences were limited to machine rounding. EC result
objects also matched the independent reference replay. Focused tests cover input
validation, confirmation, actual worker dispatch, cancellation and glyph/import
protection. These checks validate implementation parity, not a second independent
accuracy test. These historical sets do not supply independent accuracy evidence for the updated forest.

The fixed research comparison used Stockfish 18, one thread, 64 MB hash and 300,000 requested nodes
per position with full PGN history. Native Stockfish 19 and timed modes produce
different inputs. Even changing only the research node budget changed predictions,
so source parity alone cannot establish native accuracy. The original 400-move replay and new 1,000-game test address SF19 Fast separately for their respective models. Saved-input parity does not establish behavior on every browser or device;
human review remains an important validation step.

The independent EC score/material sources are pinned to v0.15.0 commit
`6f2d2628f0fbe11cb62a7dd2f9c102bb52907d53` and were verified byte-identical to
v0.15.1 commit `4932c9231517f6fd75e5a97902b207c7dc82e61f`, the latest stable
release checked on November 3, 2026. This is source equivalence, not equivalence
of complete applications or their engine collection. Source pins, full outcomes,
selection limitations and sensitivity results are retained in the public study.

Prepared with OpenAI Codex assistance. No upstream contribution, human manual
test is claimed.

# Optional Maia Lab candidate views — November 29, 2026

Draft #414 follow-up requested by the owner after previewing the automatic-only
revision. Native candidate: `637d07d351c06ab084b3a66ef53d054ae39cf86b`,
tree `345a4fbb8276268c7ce02be52944bb357c994a93`.
No merge or production deployment. The [styling alignment record](2026-11-29-chart414-alignment.md)
remains valid for contrast, percentage precision, line widths and fills; its
selector-removal decision is superseded by this optional-view update.

## Final selection behavior

- **Automatic** is selected whenever Lab opens. Its selection is unchanged:
  the same natural-move set as the compact chart, at most six and often fewer.
- **6 moves** and **8 moves** are optional expanded views. Reserve the best
  three available evaluated roots, then any known native puzzle-solution
  continuation for the reviewed position. Native king-to-rook castling UCIs
  normalize to standard UCI. Illegal solutions and unrelated variations are ignored.
- Reserve the highest-peak blunder reaching at least 5% at any sampled rating.
  Fill remaining places by descending peak probability across all 21 ratings,
  including further blunders. Deduplicate; show fewer moves when fewer legal
  candidates have evidence. The six-move list is a prefix of the eight-move list
  for the same evidence. Neither mode adds inferred probabilities or searches.
- A puzzle continuation comes only from a native `good`/`win` child on the
  reviewed position. Existing solving, visibility and analysis gates still
  withhold the entire snapshot while assistance is disallowed. No alternate
  puzzle adjudication, raw solution replay or server API is introduced.
- Switching the rating slider does not change selection for fixed evidence;
  arriving engine/policy evidence can still update candidates. Returning to
  Automatic restores its set. Closing/reopening resets to Automatic; the choice
  is not a saved engine preference.
- Chart, Move map and candidate table use the same chosen set. Description links
  may inspect legal moves outside it without adding curves. All new chart styling,
  compact sizing, raw probabilities, model/history and search behavior remain intact.

## Validation

- **516 full native UI tests pass; 33 focused chart/Lab/puzzle tests pass.**
- Full frontend build/type checks, focused typed lint/format and native
  pin/departure checks pass. New Automatic text exists once in each of all ten
  native catalogs (plus source English), with no placeholders; existing translated
  Show candidates and count labels are reused.
- DOM tests render the actual Lab controls from each locale's catalogs, check
  accessible selector names/options, Auto/6/8 transitions and reset on reopening.
- Selection tests retain very rare strong answers and a separate puzzle answer,
  multiple popular blunders and a move most popular at a lower rating. They check
  deduplication, raw-policy immutability, legality, castling, underpromotion and
  terminal positions. Puzzle integration tests withhold hints while solving.

Automated/browser checks are distinct from independent human acceptance. GitHub
CI is tracked on the paired draft PRs; the public application is not deployed.

## Live browser comparison

The real analysis page loaded `manifest.2789f62b.js` and completed local Maia3 5M
(history on) and SF19 analysis of
`5rk1/3Q1p2/6p1/P5r1/R1q1n3/7B/7P/5R1K b - - 0 1`.
At rating 2600, the selector started in Automatic with four curves. Switching to
six and eight produced exactly six/eight curves and table entries; switching back
restored four. Move map followed the eight-move set while the compact chart stayed
at four. Close/reopen restored Automatic and the native primary viewing rating.
No browser errors were observed. Existing private smoke checks passed.

| Automatic | Optional six | Optional eight |
| --- | --- | --- |
| ![Automatic](assets/chart414-modes/auto.jpg) | ![Six moves](assets/chart414-modes/6.jpg) | ![Eight moves](assets/chart414-modes/8.jpg) |

[Observed rows and counts](assets/chart414-modes/observations.json) preserve the
browser values: the 2.0% `Qxf1+` mating answer and 54.0% `Qe2` blunder remain;
expanded views add other ranked engine/policy choices, including `Nf2+`.
These are real browser outputs for this model/history/evidence, not a promise
of identical maiachess.com probabilities or independent human testing.

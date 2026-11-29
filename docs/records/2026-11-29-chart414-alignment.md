# Chart alignment follow-up — November 29, 2026

Unmerged draft update for #414 and Dash1971/lila#13, requested after the owner
reviewed the initial chart preview. No public deployment is authorized.

Native candidate `dc9bd7d6a6d26f8f654b06a03bf15cf4b23563a8`, tree
`1e3b3479cd0aa291fdc1ea28348ff9c97fe72e60`.
The [November 27 record](2026-11-27-rating-chart413.md) remains historical evidence
of the first draft. Its separate Lab6/8 selection, label colors, precision and
extra line emphasis are superseded here; its original screenshots are unchanged.

## Changes

Match Maia frontend `50083f295d7043b54eeaa2f53f459b1c5aee9937`'s existing
`movesByRatingLayout.ts`/`MovesByRatingArea.tsx`. These files were checked unchanged
at upstream main `342b34754d5432187d4a95d4db9f5e38e178411e` on November 29.
GPL-3.0 attribution is retained in the shared helper.

- Text labels and chart hover readouts use the upstream same-hue lightening
  toward 4.5:1 against the native panel color. Curve/point quality colors stay
  unchanged. Frozen examples on moss: `#238b45` becomes `#4fa564`, `#cb181d`
  becomes `#f5665a`; already-readable `#ffffcc` stays unchanged.
- English chart precision matches Maia: below 0.05% becomes `<0.1%`, 0.05% through
  below 9.95% uses one decimal (including `8.0%`), and higher values use whole
  percentages. Intl preserves all ten locales' decimal/percent notation. Raw
  probabilities and detailed candidate metrics are not rounded in storage.
- Widths are 4/3/2.25/1.75/1.5/1.25px by descending selected-rating probability,
  with full base opacity. No extra top-three or Stockfish-best styling.
  Uniform 20%-to-zero washes are drawn behind every line; hover dims other
  curves/text to 0.18 and washes to 0.15, bringing the active curve forward.
- Remove Lab's six/eight dropdown, its state/handler and unused control styles.
  Lab's chart, map and table now share the compact chart's automatic natural-move
  set (up to six), preserving a rare best engine answer. No arbitrary padding
  to six and no slider-dependent candidate-set change after evidence completes.
- Description links can still inspect a legal strong move outside the automatic
  chart set; selecting one updates its details/board without adding a curve.
- Keep native compact sizing, translated copy, axes, badge/arrow behavior,
  engine inputs, raw policies, search budgets and whole-game review unchanged.
  No new prose/catalog keys. Existing unused count translations are retained.

## Validation

- All **511 native UI tests pass**; **22 focused chart/Lab tests pass**.
- Full frontend build/type checks, focused type-aware lint and formatting pass.
- Regression checks cover upstream contrast examples, tiny/threshold percentage
  formatting and German/French notation, uniform ranked lines/fills behind all
  curves, automatic Lab/compact candidate parity, selector removal, keyboard,
  hover, gaps and raw probabilities.
- Current native pin/tree and exact departure register checked by existing
  companion validators; no new tooling or dependency is introduced.

Browser captures and localized rendering checks below describe the updated
candidate; automated interaction is separate from human acceptance.

## Browser evidence

[All ten compact locale renders](assets/chart414-alignment/locales.jpg) use the
same fixed real Maia3 5M/SF19 rare-answer capture from the original record. The
baseline column retains the original renderer; the draft column uses the updated
shared renderer. Test annotations remain English. [Measured text bounds and
colors](assets/chart414-alignment/locale-bounds.json) pass in all ten catalogs.

Remaining presentation adaptations: the compact frame/font/margins and label
placement attempts, native axis-title styling, numeric-only rating marker,
dot/connector geometry, translated numeric notation and native keyboard/hover
integration. Missing rating samples remain gaps rather than becoming zero.
These changes do not imply identical model probabilities or search evidence.


The final candidate's real browser analysis page was checked separately from
those fixed-output fixtures. It loaded the updated compiled manifest, completed
local Maia/Stockfish analysis and showed the contrast-adjusted labels, uniform
fills and ranked curves in both compact and Lab views. No count dropdown was
present. End selected 2600 with updated percentages; Move map displayed the same
automatic candidates; clicking description-only `Nf3` inspected its details and
board while leaving the two plotted opening moves unchanged. No browser errors.

![Updated Lab at rating 2600](assets/chart414-alignment/lab.jpg)

[Mobile layout](assets/chart414-alignment/mobile.jpg) retains the slider below
the chart. These are browser-operated checks, not a claim of independent human
acceptance or a production deployment. Existing private smoke checks passed for
homepage, analysis, editor, PGN replay, local assets, WebSocket upgrade and origin
rejection. Public source remains unmerged; GitHub CI is tracked separately.

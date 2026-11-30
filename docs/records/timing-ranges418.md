# Lichess timing ranges — draft validation, November 30, 2026

[Issue #418](https://github.com/Dash1971/mute-chess/issues/418) tracks the same
exact-preset pacing bug corrected in Mobile Maia Preview
[#290](https://github.com/Dash1971/maia-chess-android-preview/pull/290).
This is source/test evidence only. No merge, deployment, game creation or service
change was performed.

## Compatibility contract

New production snapshots use `lognormal-lichess-controls-personality-v4`.
The configured initial seconds plus forty increments selects bullet below 180,
blitz below 480, and the unchanged default distribution otherwise. The category
also selects the final personality cap. The lognormal sample, rare-pause order,
rounding, five style multipliers, inference accounting and low-clock wait cap
are preserved.

The policy hash already includes the timing identifier. Hash validation now
uses the snapshot's supported timing identifier so old v3 hashes remain valid.
The v2/v3 sampler and v3 caps retain their exact previous behavior. No stored
snapshot, roster, personality, identity, rating or move seed is rewritten.
Human-conditioned, automatic, Arena and historical study snapshots keep their
wrapper contracts and inference inputs.

`lila-adapter/test/fixtures/frozen-timing-v3.json` contains synthetic fixed-seed
factory outputs captured **before changing the implementation**, using source
main `813edfb827d2ea81d5299e052d42349740a57b1f` and timing-module SHA256
`51d9cc3cc0f5694815fc2601a771a9d1da54736f5724e6958e7aaff60d81f4d8`.
That module matched the deployed version during the preceding review. The
fixture includes five snapshot types, original inference requests and 24 timing
vectors for both base and rare-pause draws. It uses no live user/game data.
The existing frozen v2 fixture is also checked against those captured targets.

## Focused validation

The initial 37-test range/compatibility file ran against the unchanged old
module: 22 assertions failed and 15 passed, with no skips. Those failures include
the incorrect categories and the absent v4 behavior. Expected timings use
independent fixed values from the Mobile Maia change rather than deriving their
expectations from Mute's classifier.

The corrected implementation passed 54 focused tests. After adding the
explicit timing-off automatic/Arena wrapper regression, the complete adapter
suite passed **172 tests, zero failures, zero skips**, on Node 24.22.1 using the
existing locked dependencies in the Linux build environment:

```sh
node --test lila-adapter/test/*.test.mjs
```

Coverage includes:

- 179/180/181 and 479/480/481 seconds; the same boundaries reached through
  increments; fractional-minute and custom controls such as 1+1, 2+0, 2+1,
  2+2, 5+0, 5+3, 7+1, 7+2 and 7.5+1.
- All five style multipliers and their bullet/blitz/default caps; rare-pause
  threshold and order; millisecond rounding; unchanged rapid/classical and
  historical clockless behavior; remaining time not selecting the category.
- Timing off consuming no randomness; background/Arena forcing timing without
  changing a timing-off personality; direct and human-conditioned new games.
- Captured v2/v3 hashes, timing, inference seeds/settings and immutable wrappers;
  new hashes only for new snapshots; rejection of timing-version edits without
  the matching hash.

JavaScript syntax and diff-whitespace checks passed. Existing historical Dart
reference files remain unmodified. No UI strings, dependencies, native fork pin,
clock/rating implementation, service configuration or general tooling changed.
Task-owned test scratch is removed after committing source and compact evidence.

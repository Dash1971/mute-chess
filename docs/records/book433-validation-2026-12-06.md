# Book move implementation validation — December 6, 2026

Initial native candidate: `e979e47cfb7bbc9b1075426dda8fe343e0582565` / tree `5acdc6acf620afb97616b9b00a1238bab12b3be0`.
This record describes automated source and component checks; it is not a release,
live Stockfish review, human manual test or runtime security verification.

The change gives Book precedence through the last named-opening ply, using the
existing table and EPD normalization. Book is display metadata, never a stored
NAG. Fresh full review withholds computed grades there while retaining evidence
for later classifications, imported annotations and native metrics. Counts and
navigation skip Book moves. The text, icon names, help and nonvisual announcement
use the existing native catalogs.

Validation used a task-owned source worktree on Macmini New, with the existing
Node 24.22.1/pnpm 12.9.0 build environment. Scratch stayed below 1 GB; the source
worktree/build output was removed after preserving the pushed source and compact
evidence. Original release build receipts and runtime services were untouched.

- `node ui/test`: **524 tests, 38 suites, all passed**, zero skipped/cancelled.
- Eight dedicated Book tests cover download failure/retry/coalescing, the exact
  fork-trick line, both colors, unmatched intermediate positions, no match,
  edited lines and sideline isolation, post-boundary evidence, import/PGN
  preservation, all ten catalogs, transpositions, Fried Liver, fresh-review
  integration/cancellation, summary counts/navigation and nonvisual details.
- `./ui/build --no-install analyse`: passed TypeScript, JavaScript, Sass and i18n
  generation (including lib, bits, chart and editor dependencies).
- Focused type-aware Oxlint: zero warnings/errors. Focused Oxfmt, style lint and
  `git diff --check`: passed. Generated declarations contain both Book keys;
  the checked bootstrap declaration was restored after build.
- Native source catalogs and all ten destination catalogs parse with the same
  two keys and no placeholder differences. Runtime locale rendering was also
  checked in Chrome.
- Companion `check-upstream.py --native`: passed exact departure parity (490 native
  paths, 26 areas; WebSocket departures unchanged). All 16 native-source helper
  tests passed.
- [Component previews and browser checks](../screenshots/book433/README.md):
  desktop/mobile screenshots, ten translated labels, accessible icons, normal
  grading after the boundary, no narrow-screen overflow or page errors.

The existing Node test harness emits nonfatal `no indexedDB` diagnostics in its
jsdom environment; the test runner reports all 524 tests passed. No new real
Stockfish searches were used for these checks. Existing saved-evidence classifier
regressions ran as part of the complete native UI suite.

The companion pin and security inventory describe this unreleased native
candidate. Native review/merge and final pin confirmation remain prerequisites
for merging the companion. Public deployment is separate and still requires the
existing release procedure and fresh active-release security verification.

Implemented and checked with OpenAI Codex. The owner requested implementation of
issue #433 following the agreed plan and opening both PRs, then requested mockups
and authorized preview/testing/screenshots. No new general tooling was added.

## Approved Book summary follow-up

The owner approved the aligned Book row and requested clickable counts without
the redundant footer. Updated native candidate: `491c1475dd0b4735749fef6c64be9d82fa99c62a` /
tree `100e7a6f38d8f93294cc96ce80b00db716617c95`. The companion pin/inventory now identify this candidate;
the earlier receipt above retains its original tested source identity.

The row follows Brilliant, shares the existing symbol/label grid, and counts each
color's reviewed Book moves once. Each count advances to the next Book move for
that side, wrapping after the final one. Zero counts are disabled. The new
count-action message ships in all ten native locale catalogs with matching
`%1$s`/`%2$s` placeholders. Other grade totals still exclude Book; engine scores,
accuracy and ACPL are unchanged. There is no added footer.

- Complete native UI suite: **527 tests, 38 suites, all passed**.
- Focused Book/summary suite: **14 tests passed**, including both-color counts,
  imported-grade exclusion, next/wrap behavior from a nonzero initial ply,
  cleared/empty state, native click callbacks, row placement and no footer.
- Analysis UI build passed TypeScript, JavaScript, Sass and i18n. Focused
  type-aware Oxlint/Oxfmt and `git diff --check` passed. The generated declaration
  includes the new count key; the checked bootstrap declaration was restored.
- [Actual summary browser checks](../screenshots/book433/summary-browser-checks.json)
  passed for all ten locales at 736px, 390px and 320px, with localized action
  names, native count navigation/wraparound, consistent alignment/spacing,
  disabled zero counts, no added footer/overflow and no page errors.
- [Updated summary captures](../screenshots/book433/README.md#approved-classifier-summary)
  use the native summary renderer/navigation and fixture review data. They are
  automated component evidence, not a live full-game review or human manual test.

The existing jsdom nonfatal indexedDB diagnostics remain. The browser fixture
loads the native icon font normally supplied by the application page shell and
waits for responsive fonts before measuring layout. No source changes were made
to deployment tooling, services, classifier thresholds or runtime verification.

## Review follow-up: optional opening metadata

[Review finding](https://github.com/Dash1971/lila/pull/19#issuecomment-7452127256):
a failed opening-table download propagated out of `verifyBrilliants()` and
prevented its ordinary move-classification pass. Book metadata must be optional.
The finding was confirmed against the code; the new integration regression
failed with a network error on the preceding native candidate.

Updated native candidate: `9c9beca848c826191f048ea1ed5ab94a4b4af643` / tree `61738d513e50b17544ac151bee814371aa759d73`.
The loader rejection now falls back to no Book boundary. The existing
abort/current-mainline check still runs immediately afterward, and successful
opening-table loads retain the same Book behavior. Loader retry semantics are
unchanged. The regression tests both network rejection and HTTP 404, checks
successful classification/grade publication with Book unavailable, and verifies
that temporary engine state is released. No user-facing string or UI changes.

- Complete native UI suite: **528 tests, 38 suites, all passed**.
- Focused `boardReview`, `bookReview`, `noSweatFullGame`: **25 tests passed**,
  including loaded-table behavior and existing cancellation/evidence checks.
- Analysis UI build passed TypeScript, JavaScript, Sass and i18n generation.
  Focused type-aware Oxlint and Oxfmt passed, with zero lint warnings/errors.
  `git diff --check` passed; checked i18n bootstrap restored after build.
- Companion exact departure/source checks remain at 490 native paths and the
  existing native-source helper suite passed all 16 tests.

Existing UI/screenshots remain representative; no browser requalification was
needed for this rejection-path-only change. No staging services, public runtime,
release metadata or deployed verification records were modified. Original
validation records and their commit identities above remain preserved.


## Owner color follow-up and staging check

Native candidate `7c4452c78e8fa9336ef5c84cf8ee0607cdbd7587`, tree
`cba9b50cd98ee35d6993fbfca20875be131e2c92`, changes only the Book SVG badge
fill and summary label/count color to `#D5A47D`, matching the owner's Chess.com
reference tan. The screenshot's Display P3 color was converted to sRGB for the
comparison. No text, icon geometry, grading, navigation or footer changes.

- Existing focused Book/summary tests: **14 passed**.
- Complete UI build, focused type-aware Oxlint and Oxfmt checks passed.
- Source helper verified the exact native commit/tree before and after the UI
  build. Existing backend and WebSocket builds were reused without claiming a
  rebuild; runtime configuration hashes remained unchanged.
- Existing private staging smoke passed: homepage, analysis, editor, PGN replay,
  assets, WebSocket upgrade and untrusted-origin rejection; COOP/COEP retained.
- Fresh native browser engine review completed on the fork-trick line, with
  **5–5 Book counts**. White/Black count clicks selected `e4`/`e5`. Computed label
  and both count colors were `rgb(213, 164, 125)`; the actual board badge SVG
  circle had `fill="#d5a47d"`. No JavaScript page errors. The automated capture
  below uses actual engine results, unlike the earlier component fixtures.

[Current staging summary](../screenshots/book433/reference-tan-summary.png).
The owner reported that staging looked good before requesting this color
adjustment; acceptance of the updated color remains with the owner. Both PRs
remain drafts. No public release, RELEASE.json, deployed inventory or public
security verification records changed. Private staging's existing independent
midnight timer remained enabled/active, with cutoff December 7, 2026 at 00:00
Asia/Tokyo; no extension or scheduler changes.


## Acceptance and merge identity

The owner accepted the reference tan and authorized merging both PRs after CI
and deployment. Native PR #19 merged as
`236891dc6785f8e0eb268f3cba254fb4596910a9`, with the identical reviewed tree
`cba9b50cd98ee35d6993fbfca20875be131e2c92`. The companion source authority and
source-target inventory now pin that merge commit. Earlier test/build receipts
retain the candidate IDs they actually checked. Deployment is a separate step
and requires the normal main, build, live and security completion checks.

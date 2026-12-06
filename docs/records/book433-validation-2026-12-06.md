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

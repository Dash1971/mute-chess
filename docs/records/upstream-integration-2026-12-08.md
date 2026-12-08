# Upstream-sync candidate — December 8, 2026

[Issue #447](https://github.com/Dash1971/mute-chess/issues/447) prepares a single
release batch with the shared classifier and guide. This record describes a
source candidate, not a deployed release. Production admission and services
were unchanged during preparation.

## Source and merge order

- Lila upstream: `22180fa12c0a03e872ab33f3aba93df1eede22dc` →
  `c24d8ea79fbfbbb257c93ba89c1ff5e8a334daaa` (106 commits).
- Native merge candidate: `237446754a02c55519870243814a6ad63887c3c8`, tree
  `a80e126db2cab919e79339044abe56c9ee08034e`.
- WebSockets: `5089b84b5fe2da3f3e9e69d29363115cfddfc758` →
  `8f11c5dc65f1cf95a5261747c45caead951c86ad`.

[Native #21](https://github.com/Dash1971/lila/pull/21) is stacked after
[native #20](https://github.com/Dash1971/lila/pull/20).
[Mute #446](https://github.com/Dash1971/mute-chess/pull/446) carries the classifier
pin and [#445](https://github.com/Dash1971/mute-chess/pull/445) owns the shared guide.
Merge the native classifier, retarget the native upstream PR to main, then
integrate its companion and the guide as one release batch. Refresh pins to
actual merged native commits/trees if GitHub creates a different merge commit.
Fast-forward the fork’s untouched `master` mirror from `22180fa12c` to
`c24d8ea79f` at merge time. Keep native merge history; never squash away the
upstream second parent.
The unrelated native win-rate experiment #12 is outside this batch.

## Resolutions and retained behavior

The trial identified three conflicting files:

- `bin/package.json` and `pnpm-lock.yaml`: adopt upstream's `^5.12.1` parser
  declaration and matching frozen 5.12.1 resolution. Upstream now supplies the
  #318/#426 security upgrade, so `bin/package.json` ceases to be a departure.
- `ui/analyse/src/local/localAnalysisEngine.ts`: retain upstream's boundary at
  the final played game move and its persisted engine metadata; keep Mute's
  selected-engine identity, imported marks, classification and cancellation.
  Classification-currentness checks use the same game prefix, so later analysis
  moves cannot silently cancel an otherwise valid post-game review. Standalone
  analysis still belongs to its entire editable line.

All four registered derived-copy upstream blobs are unchanged. Native rules,
clocks, ratings, Nostr account identities, capacity, managed-bot policies, owner
Arenas and the gateway's reviewed feature boundary remain in place. The existing
Quiet Signal stylesheet overrides upstream's new default dark shades, preserving
Mute's established palette. Upstream's move-list tag changes are paired with its
CSS constant changes.

WebSocket application configuration and Netty binding had two conflicts. Keep
upstream's multi-port implementation and apply the existing configurable host
to every bind. Both templates retain the scalar `http.port` and the list
`http.ports` with the same private port (29664 for public installation, 19664
for development), and `http.host = "127.0.0.1"`. The new server uses the list;
the serving older server uses the scalar. This keeps a symlink-only rollback
on the correct port while the shared configuration remains in place.
The scalar-only predecessor was insufficient for the new default port list;
the first candidate’s list-only templates were insufficient for rollback.
No live configuration was edited during preparation.

Review regression: the rollback test failed on both original candidate templates
(the old reader would select default 9664 instead of 29664/19664). With both
keys present, old- and new-reader tests pass for both templates, including the
loopback binding assertion.

Upstream now provides Racer room-existence and SRI validation, and Netty
4.2.21.Final for core modules directly. Remove the duplicate security-fix hunks
and the broad Netty override. Staged-JAR validation found Lettuce still selected
`netty-codec-dns` and `netty-resolver-dns` 4.2.17.Final, so retain pins for only
those two modules at 4.2.21.Final. Keep Jackson 2.18.11 alignment, public friend
names, restart-safe managed presence
and all existing WebSocket regression suites. The exact departure register
shrinks from 485 to 484 Lila application paths and from 16 to 13 WebSocket paths.

## Security review

The selected native ancestry includes the published fixes for
GHSA-pvph-fgvp-c6j2, GHSA-33vp-rvc9-33x9, GHSA-xr77-j2mr-26mm,
GHSA-r8cm-5xw5-3ch8 and GHSA-gxx3-358h-4cgg. Existing diagnostic ownership,
participation and quiet-category controls for GHSA-wf7m-9289-27hf remain.
This ancestry review is source evidence; it does not by itself verify the
running classes or settle an advisory without its application/route context.
The target inventory records the remaining source decisions without changing
report rules or clearing any live report.

Staged WebSocket JARs confirmed Netty 4.2.21.Final, Jackson Databind 2.18.11,
Logback Classic 1.6.8 and scalachess 18.1.1. The newer WebSocket Scala 3.10.1 /
sbt 2.1.2 build and staged package work with the existing Java 21 JDK and SBT
launcher. No host/runtime installation or service upgrade was performed.

## Validation at preparation

On Macmini New, isolated task-owned checkouts (no preview services started):

- Frozen pnpm installs, all **498 UI tests**, TypeScript, Sass, translation
  generation and the normal focused native UI build passed.
- New native regressions cover appended post-game moves, stale in-game edits
  and retained engine metadata/identity.
- Full WebSocket compile, formatting, tests and `stage` passed, including managed
  presence restart, finished-round cleanup, friend payloads and SRI validation.
- Exact departure and derived-copy validation passed. All 16 existing Lila
  source/register tests passed locally.
- GitHub native UI/build and upstream drift checks passed; full native/companion
  CI status remains available on the PRs and must be checked on final heads.

The upstream Crowdin import contains existing trailing whitespace in three
Swiss German translation lines; it is retained as upstream text, not silently
reformatted as a new Mute departure.

Before deployment, use the existing release checks on the serving baseline,
then build the merged source. After activation verify the exact release/native
commit/tree, staged dependencies, browser sanitizer, runtime fingerprints and
fresh security record; require the existing OpenClaw `inventory_verified=true`.
Keep all unresolved advisory findings visible. No new deployment framework,
maintenance scheduler or classifier exception is part of this change.

# December 19 upstream-sync candidate

This record describes source preparation, not a deployed application or a live
staging acceptance run. The existing release-candidate installer draft #453 is
separate. No services, admissions, runtime installations or report rules are
changed by preparing this candidate.

## Selected sources

- Native upstream: `c24d8ea79fbfbbb257c93ba89c1ff5e8a334daaa` →
  `e3d5db6a1e911daca10dcb10c9cd7deeaf802ee1` (95 commits).
- Native merge candidate: `0fe5eaa407b31fcda2cf244fc8fe327a6e086d85`, tree
  `f6e4db8a6527b196af392117b7511a9742d4ec79`.
- WebSockets: `8f11c5dc65f1cf95a5261747c45caead951c86ad` →
  `c67d5530b9470c1134cc566c474cf9500b21abb6` (one Netty dependency update).

Native PR #22 merged as `b9a1ef365a686f68703d9950e4859b85fa381ec7`, with
the identical tree `f6e4db8a6527b196af392117b7511a9742d4ec79` as the
tested candidate above. The companion pin records this actual merged commit.
The upstream mirror was advanced by fast-forward only to the selected upstream.

The native candidate preserves both parents of the upstream merge. The fork's
`master` mirror remains an unmodified upstream tree. Native merge history is
retained, and the companion pin matches the actual merged native commit/tree
before building merged Mute main. The unrelated native win-rate
experiment remains outside this sync.

## Conflict review and retained behavior

The trial found four conflicted paths:

- `app/views/base/page.scala`: adopt upstream's head-content transformation fix
  while retaining Mute Open Graph metadata, translated description and icons.
- `app/views/user/show/page.scala`: adopt upstream's `scalalib.json.SafeJsonStr`
  type while retaining public-name/profile integration.
- `pnpm-lock.yaml`: take the updated upstream lint graph and Undici 8.14.1,
  aligning the existing exact override while retaining the other reviewed pins.
- `ui/lib/src/ceval/protocol.ts`: adopt upstream's whole-printout rejection when
  the primary PV is a bound. Retain Mute's accepted skipped-depth and same-depth
  re-search windows, distinct candidates, same-depth completion, and the last
  complete MultiPV result on timed stops. Lower-depth printouts are discarded.
  Regressions cover both primary-bound forms and recovery on the next valid
  printout alongside the existing rank-window tests.

Upstream moves safe JSON serialization into scalalib. The Mute organization
hook now uses native `structuredData`; the existing malicious-key/value
round-trip test exercises the actual shared `safeStringify` implementation.
The existing release artifact check accepts that exact source shape and requires
the actual `scalalib/json/Json$.class` fingerprint in matching build evidence.
Both older baseline shapes remain checked, with negative serializer/caller tests.
No private replacement serializer is introduced.

Upstream scalalib also changes bounded random selection to return an Option.
Port the three guarded Mute call sites using the native orZero idiom for
non-empty indexed pools and contains(0) for the two-way color choice. Existing
empty-pool guards, uniform candidate selection and game policies are retained.
Remove the catalog test's obsolete Perf.nonEmpty alias assertion; its preceding
latest.isDefined assertion retains the identical underlying check after upstream
removed that export. Application compilation passed before this test-only port.
The Arena locale regression now checks upstream’s unified `newTournament` key
in place of the deleted `createANewTournament` key. All 31 tested keys are
present in each of the ten supported catalogs (using native source English
fallback for en-US). This is a test-key port, not a change to UI copy.

All four registered derived-copy upstream blobs are unchanged. The departure
inventory covers 489 native paths and 13 WebSocket paths. Five additional
translation paths fill upstream Hindi/Portuguese gaps under the ten-locale
policy; the other native/WS integration footprint is unchanged. Existing friend names,
managed presence/restart cleanup, port rollback compatibility, account identity,
game policies, analyses and supported feature boundaries remain part of the
retained integration. New upstream routes do not become publicly supported
without the gateway's existing explicit policy.

## Dependency and advisory review

Upstream supplies Netty 4.2.22.Final. Align the retained native overrides and the
two WebSocket Lettuce DNS overrides to that version so older local pins cannot
downgrade the selected upstream. Retain Jackson 2.18.11 and the other existing
reviewed overrides; require resolved/staged dependency verification before a
release. Undici 8.14.1 is browser/build tooling, separate from Node's embedded
runtime Undici.

[CVE-2026-155000 / VSCODE-883](https://jira.mongodb.org/browse/VSCODE-883)
concerns MongoDB for VS Code through 1.18.3, rather than MongoDB Server. The Mute
service uses `mongod`, JVM database clients and the Maia adapter, and does not
load that extension. Record this product-applicability decision in the reviewed
inventory; it is not a server-version fix or a reason to change report predicates.
Keep live reporting/inventory reconciliation separate from this source candidate.
The existing MongoDB target stays 8.0.40, which contains the December 8 server
fixes. MongoDB 8.0.41 is a later routine patch in the
[vendor release notes](https://www.mongodb.com/docs/manual/release-notes/8.0/);
installing it is outside this application-source sync.

## Validation boundary

The isolated frozen dependency install and all 500 native UI tests pass,
including both bound-primary regressions. New translation-key parity was checked
across all ten supported catalogs. Local checks also pass: the exact departure/derived-copy check, all 18 native
source-helper tests, all 53 deployment tests, and the new source-shape guard
against the actual candidate files. These are automated source checks, not
human browser acceptance. Final native/companion CI and isolated build results
must be recorded on the final PR heads before merge; a future release still
requires the normal staging, live acceptance and fresh security verification.

# Upstream cleanup #423 — 2 December 2026

This record preserves the source decisions and initial validation for
[#423](https://github.com/Dash1971/mute-chess/issues/423), implemented by
[Lila PR #16](https://github.com/Dash1971/lila/pull/16) and Mute PR #424.
Both were subsequently merged and included in the owner-authorized
[verified December 2 deployment](release-2026-12-02.md). The original source
record itself did not authorize operations or data changes.

## Decisions

- Restore upstream's eight-character ASCII alphanumeric game-ID expression.
  Keep both lobby request paths and their regressions, including mixed-case IDs
  and rejection of underscores, hyphens, path/query input and wrong lengths.
- Restore upstream JSON helpers and Ublog callback wiring. User-provided JSON
  uses the upstream `safeJsonValue` serializer via `AssetFullHelper`; Mute's
  constant/server-configured Organization metadata uses `structuredDataTrusted`.
  The regression tests call the real serializer and the real Mute renderer.
- Restore upstream's inline chat moderation permission/new-timeout gates.
  Remove the private production helper and reflection-only test that existed
  just to test that helper. Preserve Mute's separate native chat integration.
  Existing permission tests and negative verifier regressions remain.
- Restore upstream activity reading. Upstream suppresses diagnostic activity
  at creation; the read-only audit found no historical references to migrate. If
  a diagnostic forum category is ever created, it must use `quiet: true`;
  otherwise diagnostic post text can appear in public activity.
- Restore upstream's `GET /insights` declaration. Mute's existing native feature
  list still blocks `Insight.home`. The existing route-parity exception list
  documents the eight-character game-ID collision at the gateway; no feature
  allowlist or gateway behavior changes.

Four application files now exactly match the selected upstream commit
`22180fa12c0a03e872ab33f3aba93df1eede22dc`: `ui/lib/src/game/index.ts`,
`modules/ui/src/main/ui/bits.scala`, `modules/ublog/src/main/ui/UblogStructuredData.scala`
and `modules/activity/src/main/ActivityReadApi.scala`. The removed private chat
suite is a fifth retired departure. The exact application-file register goes
from 488 to **483**, with the existing sole CI metadata-file exclusion unchanged.
The remaining 11 WebSocket patch paths are unchanged.

There are no new UI strings, changed game policies or newly exposed features.

## Read-only data evidence

The production audit already recorded in #423 on 2 December found:

| Stored references | Count | IDs containing `_` or `-` |
| --- | ---: | ---: |
| Native `game5` | 83,633 | 0 |
| Adapter `nosweat_game` | 79,802 | 0 |
| Research `nosweat_study_game` | 3,849 | 0 |

All checked IDs were eight ASCII letters/digits. There was no diagnostic forum
category, topic or post, and no `activity2.p` reference to an existing diagnostic
post. This is a point-in-time observation, not a database constraint or a claim
that all generic diagnostic forum POST routes are denied. Upstream ownership
and participation checks remain necessary.

## Validation and release boundary

Local focused validation passed: 51 service-boundary/verifier tests, 16 native
pin/departure tests and the exact 483-file departure check. The updated source
verifier rejects an outdented/unprivileged cross-chat deletion and untrusted raw
JSON rendering. Existing serving helper/Unicode-escaped JSON forms remain
accepted alongside the upstream implementations.

A read-only check of serving `main-2a285541a8b4-32eb4894` confirmed that its actual
chat and JSON source still passes those updated assertions. Existing compiled
JARs confirmed the exact class names below. This is compatibility checking,
not a new active-release security verification or a new build receipt.

The candidate route-parity test passed on the existing Mini Node runtime:
249 native routes; reverse coverage of 864 declarations and 307,067 generated
requests, with only the explicit closed-route exceptions. It used task-owned
scratch files and made no service/configuration changes.

The deployment contract requires retaining original build receipts and real
current-build evidence, including hashes for these upstream serializer/wiring
classes in addition to the existing chat, bits, Ublog and Mute branding classes:

- `lila/web/ui/AssetFullHelper.class`
- `lila/common/String$html$.class`
- `views/ublog/ublog$package$.class`

The existing receipt regression assertions remain required. For this source
version, chat gate regression evidence comes from the companion's positive and
negative source checks plus native permission tests; it must not claim the
removed reflection suite ran. JSON round-trip evidence comes from the actual
upstream serializer test. Preserve original failed/passed results and logs;
never populate receipt booleans without matching checks. No classifier,
publication path, monitor baseline, scheduler or runtime record changes are
part of #423.

Native and companion CI results are linked in their merged PRs. This source
validation did not claim manual browser testing. The linked deployment record
separately documents the later owner acceptance and actual production checks.

# Lobby socket identity advisory review — 3 December 2026

This is a source and route review of [GHSA-gxx3-358h-4cgg](https://github.com/lichess-org/lila/security/advisories/GHSA-gxx3-358h-4cgg) against the verified 2 December Mute release. It is not a claim that the WebSocket identity protocol has been redesigned or that a live exploit test ran.

- The reported way to obtain another player's socket random ID (`sri`) through public lobby hooks was removed by upstream `9266b0ebffd980ac82ed7abeef649c2085c282d9`. That commit is an ancestor of Mute's selected upstream base `22180fa12c0a03e872ab33f3aba93df1eede22dc`.
- The [verified release](release-2026-12-02.md) serves native `ce26f4a410b862ad21bd74e85588bd31e6babc90`. Its `Hook.render` and `Seek.render` omit `sri`. The public `/lobby/seeks` route uses `Seek.render`; lobby WebSocket messages use `Hook.render`.
- The public gateway denies Board API seek requests, including the cancellation route mentioned as an additional finding in the advisory. The lobby WebSocket remains publicly available.
- The pinned `lila-ws` still accepts a validated client-provided `sri`, and `LobbySocket.getOrConnect` still reuses cached members by `sri` without a separate authenticated-user comparison. The reviewed public payloads do not reveal another player's `sri`, so the advisory's demonstrated impersonation chain is interrupted. That finding does not prove every possible disclosure path absent.

Keep this candidate in review until the remaining socket-binding question is resolved or the existing classifier can represent a scoped decision without hiding it. Reassess immediately if a new public `sri` exposure or Board API route appears. No report rule, monitoring control, WebSocket protocol, or live service changed in this review.

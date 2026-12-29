# Runtime inventory correction — December 21, 2026

The December 19 application release passed its committed read-only security artifact check, but publication of its current-release verification stopped because the inventory named `libexpat1` 2.7.4-1ubuntu0.4 while APT had installed 2.7.4-1ubuntu0.5. The active release remained unchanged. A fresh APT index update on December 21 found no pending packages. Package integrity and the absence of stale mapped libraries were checked in the release task evidence.

Cloudflared also advanced from the recorded 2026.12.0 to 2026.12.2. Its installed and running binary SHA-256 both equal `758796d8fdea3c095a6899865e50a7a80b99d12d63a6e0e881ac14dcb1da51c2`, matching the [official release checksum](https://github.com/cloudflare/cloudflared/releases/tag/2026.12.2); `dpkg -V cloudflared` passed. The binary embeds OpenTelemetry 1.47.0, `golang.org/x/crypto` 0.60.0 and `golang.org/x/net` 0.64.0. These retain the previously reviewed fixes.

This inventory change records already installed host packages. It does not deploy a new application release. The active release still requires fresh runtime verification and matching report-reader records before OpenClaw may clear reviewed findings.

The [Kid Mode API advisory](https://github.com/lichess-org/lila/security/advisories/GHSA-j5fh-rcm7-2rrx) concerns `POST /api/account/kid?v=false`. Mute does not expose that inherited route: the public gateway allowlist denies it before Lila, the production endpoint returned HTTP 404, and the focused gateway regression now checks the POST path. This is a route-applicability decision, not an upstream fix; the report must reopen it if the gateway evidence changes.

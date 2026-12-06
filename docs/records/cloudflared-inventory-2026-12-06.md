# Cloudflared inventory reconciliation — December 6, 2026

The Book #433 release baseline found installed/running Cloudflared 2026.12.0
while the reviewed inventory still named 2026.11.2. The owner authorized a
focused installed-version review, inventory PR and resumption of deployment.
No application release, runtime upgrade, service restart or monitoring change
was performed by this review.

- `cloudflared --version`: `2026.12.0`, built December 3, 2026 at 14:52 UTC.
- Installed and running binary SHA-256 match:
  `55a73f40dfac9bee4a3bde83d8e8ff9364ba35816c4921adca949dc4fb9ba3ef`.
  This matches Cloudflare's [official Linux amd64 checksum](https://github.com/cloudflare/cloudflared/releases/tag/2026.12.0).
- `dpkg -V cloudflared`: no discrepancies.
- Actual embedded OpenTelemetry/SDK/trace are 1.47.0; x/crypto is 0.59.0 and
  x/net is 0.62.0. These match the [official tagged go.mod](https://github.com/cloudflare/cloudflared/blob/2026.12.0/go.mod)
  and retain the existing reviewed fix versions. Embedded Go is 1.27.4,
  matching the tagged module's Go directive.
- The booted kernel and inspected Java, JWT, SQLite and Expat package versions
  still match their reviewed inventory. No reboot is pending.

Only the Cloudflared observed version/date and supporting observation are
updated. Existing advisory decisions, pins, backports and unresolved findings
remain intact. This is a narrow version/provenance review, not a claim to have
re-audited every dependency or cleared all advisories. The original failed
baseline and original build/verification receipts are preserved. The normal
release procedure must still run the committed artifact checks against the
reviewed inventory and publish fresh matching security verification, followed
by existing-classifier acceptance. Historical build IDs remain unchanged.

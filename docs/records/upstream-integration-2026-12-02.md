# Lichess integration — 2 December 2026

[#421](https://github.com/Dash1971/mute-chess/issues/421) selects upstream
`22180fa12c0a03e872ab33f3aba93df1eede22dc`, advancing the prior base
`b071608bc4ce71b31cda36ffa493100e3dc3580f` by 375 commits. The native
fork merges this upstream commit as a second parent. The companion pin names
native commit `f8288f3a19ff0e49da8cf9118700b7d4aaab458f` and tree
`df90db83c904f8fbc6709aebdf0a94c313511d40`. This is source integration;
the serving release and its security verification remain authoritative until a
separately authorized deployment.

Sixteen text conflicts were resolved against Mute's existing focused UI,
game admission, bot, Insights and structured-data behavior. The copied friend
setup path now uses upstream's reserved challenge ID API. Upstream's new
`GET /insights` route was removed because Mute had kept that URL closed; the
public route parity check passes. The generated UI locale declarations were
refreshed from the merged catalogs. The obsolete minimatch 11.0.1 override was
removed; the frozen lock selects 11.0.9.

The selected upstream contains the broadcast image guard from
GHSA-grr9-822p-jwvx, so its separate local departure is removed. It also
contains the diagnostic forum ownership fix from GHSA-wf7m-9289-27hf and the
follow-up participation check. Source review found diagnostic post text still
flowed into public activity pages; a small Mute fork guard excludes that
category before both HTML and JSON activity rendering. Mute's gateway already
denies the diagnostic forum routes. The advisory remains pending for the live
release until deployment and active-release verification.

Local source checks on the existing Mini build environment: frozen pnpm
install, full Scala compile, UI build, Scala formatting, public route parity,
all 516 browser tests, and focused moderator, structured-data, relay, analysis,
Insights, feature, study and forum access tests passed. The exact departure
check covers 489 native application paths and 11 WebSocket patch paths. Native and companion
PR CI remain the final source review gates; these checks do not establish a
deployed runtime.

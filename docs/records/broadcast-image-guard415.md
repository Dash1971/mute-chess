# Broadcast image field guard — draft, November 29, 2026

Issue [#415](https://github.com/Dash1971/mute-chess/issues/415) tracks upstream
[GHSA-grr9-822p-jwvx](https://github.com/lichess-org/lila/security/advisories/GHSA-grr9-822p-jwvx).
The active November 26 release still contains the vulnerable native image API,
although the public Mute gateway denies the image-upload route (observed POST
404 with a synthetic ID). This is not evidence that the underlying code is fixed.

Native [PR #14](https://github.com/Dash1971/lila/pull/14) cherry-picks upstream
`9e8cc36cd8ca6377ab3bc656176e6091b5362195` with `-x`. The route drops the
untrusted `tag` parameter; relay image upload/delete and notifications operate
on the fixed image field. This branch builds on the waiting native chart PR #13.
The Mute companion is stacked on the chart companion PR #414 and targets native
commit `32eb48940ef581630c758e1bd94d5c6fc6ca8a63`, tree
`7b6fb579506c0227d60c619799bbfeadb3efff8d`.

These are release targets, not installation evidence. Before merge, require
native/companion CI and review. Merge native #13 then #14, update the companion
pin if the final native merge commit differs, then merge companion #414 followed
by this PR. Build and deploy the combined verified source through the existing
procedure. Refresh actual release/security verification and OpenClaw's reviewed
inventory only after activation; keep the live advisory visible until then.
No direct destructive exploit test or new public broadcast route is included.

## Release preflight, November 29

The serving release's security check detected that Ubuntu had already upgraded
`python3-jwt` from `2.10.1-4ubuntu1.4` to `2.10.1-4ubuntu1.5` on November 28.
The installed package changelog identifies the official security fix for
CVE-2026-102265 (recursive JWS headers). APT lists the installed/candidate
version in Ubuntu's security repository and `dpkg -V python3-jwt` is clean.
The release target records that observed version. Refreshing the serving
inventory/verification and one preflight retry require the owner's bounded
approval; no package install, service restart or acceptance-rule change is
proposed. Games remain open pending that correction.

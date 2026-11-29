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
commit `35bbff6c1cd0345dfde508b072954ba7bcdba500`, tree
`3266d79b7926eecd368a29d8e44c5a76bc3312e8`.

These are release targets, not installation evidence. Before merge, require
native/companion CI and review. Merge native #13 then #14, update the companion
pin if the final native merge commit differs, then merge companion #414 followed
by this PR. Build and deploy the combined verified source through the existing
procedure. Refresh actual release/security verification and OpenClaw's reviewed
inventory only after activation; keep the live advisory visible until then.
No direct destructive exploit test or new public broadcast route is included.

# December 29 upstream review

[Issue #473](https://github.com/Dash1971/mute-chess/issues/473) covers two updates.

- [Lila, 163 commits](https://github.com/lichess-org/lila/compare/e3d5db6a1e911daca10dcb10c9cd7deeaf802ee1...04c1b027cd1e7bd9b38f0c098d0cc099fa07648a) includes the new form helpers, a friend dropdown change, compression 4.0.0 and sbt 2.1.4.
- [lila-ws, 11 commits](https://github.com/lichess-org/lila-ws/compare/c67d5530b9470c1134cc566c474cf9500b21abb6...3a69119a0e99179cd7043c7a52fa5657dab03438) includes spectator presence, failed request completion and dependency updates.

The native merge preserves both parents. The four conflicts involved Arena time validation, the donation link, accessible time selection and the friends dropdown. Keep the one-minute minimum in the new form APIs. Retain Mute donation visibility and escaped public names with upstream dropdown construction. The copied user action menu and top navigation follow the changed imports and patron helper. The copied home and setup sources are unchanged.

The WebSocket patch retains the upstream watcher flag when reporting connections and still counts managed seats separately for restart cleanup. Existing tests cover presence and reset behavior. The application and WebSocket pins, native tree and reviewed source blobs are recorded in the companion inventory. Release acceptance requires separate staging and runtime evidence.

## Security review

The merged fork includes [the upstream image restriction](https://github.com/lichess-org/lila/commit/7354d649da199bf81b569ddf3001fbd613ae4bd6) after the last affected commit in [the rich-text advisory](https://github.com/lichess-org/lila/security/advisories/GHSA-jmvp-64cm-2phq). Its RawHtml.scala matches that fix. Only asset and file paths matching the restricted image pattern qualify for local image expansion. Verify RawHtmlTest and the packaged class with this release.

The frozen source still selects pnpm 12.9.0. Keep [the build dependency advisory](https://github.com/advisories/GHSA-jg5c-8mvg-5wph) visible until the package manager is updated. The sync does not upgrade it.

# Private Lichess foundation

For a fresh Ubuntu installation, start with the [installation guide](../../docs/installation.md). The notes below describe the existing native development environment.

This is the separate development environment for the native Lila application.
The old Node/Fastify prototype is retired. Maia and NIP-07/NIP-98 Nostr adapters
now connect to native Lila accounts, rounds, clocks and analysis. The separate
public deployment is described in [../public](../public/README.md).

## Sources and tools

- Lila: the fork repository, commit and upstream base in [`native-pin.json`](native-pin.json).
- WebSockets: `lichess-org/lila-ws` at `3a69119a0e99179cd7043c7a52fa5657dab03438`.
- Check out native Lila with `python3 native-fork.py checkout SOURCE_DIRECTORY`.
  Apply only `patches/lila-ws-bind-address.patch` to the pinned lila-ws source;
  it covers configurable loopback binding, Jackson dependency alignment, friend
  public names, retained SRI regression tests and application-restart
  presence cleanup; see the
  [exact departure register](upstream-departures.json).
  Upstream now supplies the Racer and SRI fixes; duplicate local hunks are removed.
  Verify the exact fork HEAD/tree and documented clean-source status before
  and after building. The remaining WebSocket patch is checked by `ws-source.py`.
  The native fork and WebSocket patch retain `security-dependencies.sbt`: Lila's Netty modules resolve
  to 4.2.22.Final; lila-ws selects its core Netty modules directly from upstream,
  with only two DNS transitive modules aligned to 4.2.22.Final locally. Jackson core/datatype modules remain aligned to 2.18.11 (#232). These
  security overrides retain the existing dependency graph and native behavior;
  recheck the resolved/staged JARs and remove overrides once upstream selects
  equivalent patched versions. Ubuntu package updates do not replace bundled JARs.
- Java 21 JDK, Node 24.22.1, pnpm 12.10.0 and sbt 2.0.11. Use the checked-in
  dependency lockfiles and the versions selected by each pinned Scala build
  (lila-ws now selects sbt 2.1.2 and Scala 3.10.1; the existing launcher and Java 21 work).
- MongoDB Community 8.0.40 and Redis 8.2.11 with the recorded Lua metadata backport are
  installed under the development directory; no shared MongoDB/Redis service is
  reconfigured. MongoDB's archive is SHA-256 checked; sbt's launcher uses Maven's
  published SHA-1 checksum over HTTPS. Record the downloaded tools and lockfiles
  when reproducing this snapshot.
- Stockfish 19's standard-chess small and large networks are downloaded from
  the pinned Lila LFS sources and checked against their full SHA-256 and sizes.
  Networks for unsupported chess variants are not fetched.

Upstream licenses and notices remain in the retained source checkouts. Lila and
lila-ws retain their AGPL licenses; third-party tools/assets retain their own
terms. The integration scripts and retained WebSocket patch were prepared with
OpenAI Codex assistance; upstream fixes retain their original provenance.
Automated validation is recorded separately from human manual
testing; no upstream contribution or claim of human testing is implied.

WebSocket overrides retain both `http.port = <private-port>` and
`http.ports = [<private-port>]`, with `http.host = "127.0.0.1"`.
The new upstream server uses the list; the previous server uses the scalar.
Keeping both equal preserves the private listener when rolling back by switching
`current` without rewriting the shared configuration. The development and public
installer templates retain their existing ports in both fields.

## Prepare and build

The scripts target the existing dedicated Ubuntu mini. They use its existing
Node runtime at `/opt/club-maia/node-v24.22.1-linux-x64/bin` without modifying it.
The host needs Java 21 JDK, curl, Git, Python 3 with venv, tar, xz, unzip and
zstd, plus `build-essential`, `pkg-config` and `libssl-dev` for the private Redis
source build with TLS. Use the complete prerequisite list in the
[installation guide](../../docs/installation.md#1-install-host-prerequisites-and-clone-the-project).

Keep the two upstream checkouts in an `implementation-sources` directory. Use
`native-fork.py checkout` for Lila and apply only the small WebSocket patch once.
Package with
`package-sources.sh SOURCE_DIRECTORY ARCHIVE_PATH`, then extract that archive
into `DEVELOPMENT_DIRECTORY/sources`. The packaging helper suppresses macOS
AppleDouble metadata, which otherwise looks like source files on Linux.

Copy the helpers to the development directory and run as its regular owner:

```sh
bash prepare-host.sh "$PWD"
bash configure.sh "$PWD"
bash build.sh "$PWD" ui
bash build.sh "$PWD" lila
bash build.sh "$PWD" ws
python3 fetch-analysis-nets.py "$PWD"
bash start-private.sh "$PWD" data
export PATH="/opt/club-maia/node-v24.22.1-linux-x64/bin:$PATH"
tools/mongosh/node_modules/.bin/mongosh \
  mongodb://127.0.0.1:27018/nosweat_lila_dev --quiet \
  --file sources/lila/bin/mongodb/indexes.js
node /path/to/mute-chess/lila-adapter/stage-catalog.mjs "$PWD/sources/lila"
node /path/to/mute-chess/lila-adapter/stage-catalog.mjs --verify "$PWD/sources/lila"
bash start-private.sh "$PWD" app
node smoke.mjs
```

`configure.sh` preserves an existing generated secrets file. Do not copy secrets,
database contents, node_modules, build products or engine downloads into Git.
This development configuration is not a production deployment configuration.
Both `configure.sh` and the Lila/UI build helpers require a clean native checkout
at the companion checkout's `native-pin.json` commit. For a preview of an
unmerged native branch, commit that branch's work and update the pin in its
paired local Mute branch first. The Lila/UI build already enforced the pin;
configuration now checks it before generating the version input as well.

For a release candidate, use the optional package arguments on the existing
private launchers as described in [exact-package staging](../public/candidate-staging.md).
That path runs assembled release JARs/assets and adapter code with external
private settings; it does not rebuild a second staging version.

## Runtime and access

| Service | Listener | Separate state |
| --- | --- | --- |
| Lila HTTP | `127.0.0.1:19663` | `sources/lila`, generated `conf/application.conf` |
| Lila WebSocket | `127.0.0.1:19664` | `config/ws.conf` |
| MongoDB | `127.0.0.1:27018` | `data/mongo`, database `nosweat_lila_dev` |
| Redis | `127.0.0.1:16379` | `data/redis` |

Forward both application ports through the existing authenticated SSH path.
Open `http://127.0.0.1:19663/analysis`; do not substitute `localhost`, because the
browser and WebSocket origin must agree. Database ports are not forwarded.

Services use transient `systemd --user` units named `nosweat-lila-{app,ws,mongo,redis}`
with memory limits, restart-on-failure and no new privileges. They are not enabled
for boot. They run as the development checkout's owner; production deployment
needs a dedicated service account, read-only release, restricted gateway,
backups, monitoring and a deliberate exposure review.

Inspect with `systemctl --user status nosweat-lila-app` and
`journalctl --user -u nosweat-lila-app`. Stop only these development services:

```sh
systemctl --user stop nosweat-lila-app nosweat-lila-ws nosweat-lila-mongo nosweat-lila-redis
```

## Validation boundary

`smoke.mjs` checks native pages, PGN replay, local assets, WebSocket upgrade and
rejection of an unrelated web origin. It only accepts loopback destinations.
Run the upstream premove, promotion, board-analysis, PGN and evaluation tests:

```sh
cd sources/lila
node ui/test premove promotion boardAnalysis pgnExport nodePGN winningChances
```

The private environment exposes development surfaces and must remain private.
After the clean native build/source checks, stage the managed runtime catalog
with `node /path/to/mute-chess/lila-adapter/stage-catalog.mjs "$PWD/sources/lila"`
from the development directory. It derives the same 10,000 records
and public aliases from the adapter inputs; the fork no longer carries duplicate
JSON. Remove only `public/nosweat-roster.json` and
`public/nosweat-bot-aliases.json` from that private checkout after stopping the
fixture stack and before the next source verification. Release packaging stages
them into the assembled release instead; see `../public/README.md`.
The `../../lila-adapter` sidecar uses `npm ci`, the pinned external model and
`configure-adapter.py`/`start-adapter.sh`. Initialize `lila-adapter/indexes.js`
only on its explicitly guarded development database. Run its Node and Python
tests and `test/integration.mjs`; `--worker-failure` kills only that private
worker and checks native failure handling. Live moves, both clocks/colors,
reconnect, Nostr replay protection, resignation, PGN and crash recovery pass.
The deployed shared Maia-driven cap is twenty games; background activity tops up to five total games, counting human games. One game per player is retained. Anonymous games are casual; Nostr accounts use native provisional 1500 and Glicko updates. The native quick-pair grid and custom time controls assign an available opponent within ±200, with no manual challenges. Build `lila-adapter/browser/login.mjs` with `node build-browser.mjs /path/to/lila/public/nosweat/nostr.js` before packaging assets.
The native stacked-premove and browser analysis extensions are documented in
[analysis provenance](../../analysis/PROVENANCE.md) and
[analysis presentation](../../docs/analysis-presentation.md). Run `prepare-analysis.py` from the main repository to prepare pinned browser assets. Whole-game review uses the native Lichess Analysis editor, accuracy and persistence, with additive verified brilliants, classified graph circles and Maia current-position expected scores. Saved bot ratings and the distinction between measured and reference-derived priors are documented in `../../docs/catalog-roster.md`; historical capacity trials are not new permission to run calibration.

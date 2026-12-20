# Upstream code and assets

Mute Chess is AGPL-3.0-only. Upstream works retain their licenses and notices; the application supplies a source archive from its footer.

[Open Human Timing](https://github.com/Dash1971/open-human-timing/tree/a46bbb13553588ed773b95ad7753d95ec8152a51)
supplies the Tempo v1 JavaScript sampler, model table and test vectors under
AGPL-3.0-only. The study uses CC0 games from the [Lichess open database](https://database.lichess.org/).
See [the timing policy](docs/bot-timing.md) for the exact files and validation.

Native board-image and game-GIF exports require the official
[lila-gif](https://github.com/lichess-org/lila-gif) renderer at
`a92511ae3be69c0c0a4002c39fa6cf92f4c93768`, AGPL-3.0-or-later. Exact source and
asset licenses and the bounded Quiet Signal theme patch accompany each release;
see [renderer provenance](third-party/lila-gif/README.md)
and [the pinned build/runtime dependency](deploy/public/gif-renderer.md).

| Component                                                 | Pinned version/source                                                                                                        | Reuse                                                                                                           | License                                                                      |
| --------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| [Chessops](https://github.com/niklasf/chessops)           | npm 0.15.1, lockfile integrity                                                                                               | Server/client rules, legal moves, SAN, FEN, game endings, Chessground destinations                              | GPL-3.0-or-later; `third-party/CHESSOPS-LICENSE`                             |
| [Chessground](https://github.com/lichess-org/chessground) | npm 10.5.0, lockfile integrity                                                                                               | Board interaction, animation, coordinates, board/piece CSS                                                      | GPL-3.0-or-later; `third-party/CHESSGROUND-LICENSE`                          |
| Cburnett chess pieces                                     | Embedded unmodified in Chessground 10.5.0's `chessground.cburnett.css`                                                       | Board artwork by Colin M. L. Burnett                                                                            | GPL-2.0-or-later, used under GPLv3; `third-party/CBURNETT-GPL2-LICENSE`      |
| [CSSLab Maia3](https://github.com/CSSLab/maia3)           | Reference source `1e13597c42d4858b7cfd7cfdae01e297263364b2`                                                                  | NumPy adaptation of board encoder, mirrored move vocabulary and UCI history handling in `lila-adapter/maia_worker.py` | AGPLv3; `third-party/MAIA3-LICENSE`                                          |
| Maia3-79M weights                                         | Official `UofTCSSLab/Maia3-79M`, FP32 ONNX export SHA-256 `3454b03ae78baa64a87b345fdb1a457265d912caec531039b074f07eda0d8010` | One shared CPU worker                                                                                           | Preserve upstream model license and attribution; weights are external to Git |

The piece attribution/license is recorded by upstream Lichess in its [COPYING.md](https://github.com/lichess-org/lila/blob/master/COPYING.md), preserved in `third-party/LICHESS-COPYING.md`. Exact SVG source forms extracted from the bundled CSS are in `third-party/cburnett-source/`.

The ONNX file is the existing Mobile Maia export, generated with `tool/export_maia3_onnx.py` from the released Maia3 architecture/checkpoint. The four legal-logit references in `lila-adapter/test/maia-reference.json` were generated against the official source revision above and checkpoint SHA-256 `3fc6181d5db789b45a15305732148757ae74efa3e0028e81ba335b462dac45c2`; export parity is tested on this host. The export's source and recipe are available in [Mobile Maia Preview](https://github.com/Dash1971/maia-chess-android-preview), with that project's licenses preserved. No Mobile Maia application/release code was modified.

The native application uses our [Lila fork](https://github.com/Dash1971/lila) of
[Lichess](https://github.com/lichess-org/lila), at the commit and upstream base in
[`deploy/lila/native-pin.json`](deploy/lila/native-pin.json), and lila-ws at
`5089b84b5fe2da3f3e9e69d29363115cfddfc758`. Their AGPL licenses and complete
source/asset notices are retained. The corresponding-source archive includes
the pinned native fork, matching Mute source and remaining small patches. No
Lichess accounts or production databases are reused.

The active Node adapter uses the exact npm sources, versions and integrity hashes
in [`lila-adapter/package-lock.json`](lila-adapter/package-lock.json), including
nostr-tools (Unlicense) and its cryptography dependencies. Python inference uses
ONNX Runtime (MIT), NumPy (BSD-3-Clause) and python-chess (GPL-3.0-or-later), pinned
in [`lila-adapter/requirements.txt`](lila-adapter/requirements.txt). Dependency
distributions carry their complete notices. Fastify, node-postgres, Zod and the
prototype's Chessops/Chessground integration belong to the retired
[`archive/node-prototype/`](archive/node-prototype/README.md); its npm integrity
records are in that directory's `pnpm-lock.yaml`.

The Mute Chess Quiet Signal knight and board are original, Codex-assisted SVG artwork. Its outlined wordmark uses unmodified Space Grotesk, SIL OFL 1.1; the font, license, checksum and pinned source are retained in `third-party/space-grotesk/`. Reproduction instructions and the AI-assisted design provenance are in `design/quiet-signal/README.md`. These assets are for this independent fork, not an upstream Lichess contribution. The earlier cyber-rook concept used Oxanium (Severin Meyer), SIL OFL 1.1; its font and notices remain in `third-party/oxanium/` for the archived exploration.

## Native analysis extensions

Mobile Maia premove projection, browser inference worker/client/encoder and En Croissant-derived classification retain their source pins and adaptations in [analysis/PROVENANCE.md](analysis/PROVENANCE.md). The independent EC scoring/material references and fixtures are under analysis/reference. En Croissant GPL-3.0 is retained as third-party/EN-CROISSANT-GPL3-LICENSE. ONNX Runtime MIT and full third-party notices accompany the browser vendor sources; exact runtime/model download hashes are in analysis/browser/config.json. Native Stockfish remains distributed by the pinned Lila source/assets and its original notices. Generated model/runtime downloads are excluded from Git and corresponding-source archives; exact sources and reproduction recipes are provided.

## Lichess puzzle database

The starter puzzle catalog in puzzles/ is a pinned subset of https://database.lichess.org/#puzzles, CC0-1.0. See puzzles/catalog.json, README.md and CC0-1.0.txt for source, selection and exact hashes. Native Lila puzzle code retains its upstream AGPL-3.0 license.

Lightning invoice and zap verification uses pinned `@noble/curves` 2.0.1, `@noble/hashes` 2.0.1 and `@scure/base` 2.0.0 (MIT), also used by the pinned nostr-tools dependency. Their original distribution licenses and package-lock integrity hashes are retained. BOLT-11 and NIP-57 are protocol references; the integration does not copy another wallet implementation.

## Native practice lesson snapshot

The 20 standard-chess practice studies (229 chapters) in `learning/` are derived
from lichess-org/lila-db-seed at `b5d06f115c51d6f12167b9629fb21f087bf2e833`, under
its MIT license, reproduced in `learning/LICENSE.md`. Original lesson explanations
and attribution are retained; local ownership and contributor memberships are
sanitized. See `learning/README.md` and `catalog.json` for reproduction and hashes.

Mobile Maia's full control-dependent human timing and independent Dart vectors
are pinned, with GPL-3.0, in [third-party/mobile-maia-timing](third-party/mobile-maia-timing/README.md).
Frozen v2/v3 policies preserve those configured-control tiers. The v4
range correction follows Mobile Maia Preview #290 at
`e5049743185516cfc3591891883b9e0b967827ad`, under the same GPL-3.0 license.
Inference counts inside the total target; the existing low-clock cap on
additional waiting remains.

Maia candidate quality uses the empirical Stockfish CP/winrate lookup and category
boundaries from CSSLab/maia-platform-frontend at
`a6e52f5c811ee18863cb2f0e81f2433a5b9905de`, GPL-3.0. The source references, original
license and provenance are retained in `third-party/maia-platform-quality/`.

## Lichess opening names

The CC0 opening table follows Mobile Maia's bundled dataset at
`8563954429c2fb53ce0fe0e16c73c5d8a73ccfe0`, from lichess-org/chess-openings
`4b8622759e7ae6f93f011cc6c83a3823401ab45e`. The native fork includes
`public/nosweat/openings.json` and `OPENINGS_CC0.txt`. See
[analysis presentation](docs/analysis-presentation.md) for reproduction and the
AGPL Mobile Maia opening/phase presentation references.

The Mute-only `mute-chess-brilliant-v1` experiment intentionally changes `!!` eligibility from the retained EC baseline. Mobile Maia and the independent En Croissant references remain unchanged; see [the exact algorithm and comparison](docs/brilliant-moves.md). Existing licenses and attribution continue to apply.

## maiachess.com analysis frontend

[maiachess.com](https://www.maiachess.com/) is credited separately from the
Maia3 engine and model sources above. Its
[CSSLab/maia-platform-frontend](https://github.com/CSSLab/maia-platform-frontend)
repository is GPL-3.0 and supplies the Moves by Rating references,
candidate-quality colors, adapted position-description logic and Move map
inspiration used in Mute Chess's native analysis interface. The retained source
versions and adaptations are recorded in [analysis provenance](analysis/PROVENANCE.md),
[candidate-quality references](third-party/maia-platform-quality/README.md) and
[position-description references](third-party/maia-platform-descriptions/README.md).

Maia Lab's rule-based descriptions adapt that frontend's revision
`15cef70619bbd7d70c5b0575af3bcf907aeed62c`, GPL-3.0. Original generator/context
source, license and adaptation notes are retained in
[third-party/maia-platform-descriptions](third-party/maia-platform-descriptions/README.md).

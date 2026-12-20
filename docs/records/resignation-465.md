# When does Maia resign? · #465

A player who just lost a queen reacts differently from one who has already chosen to fight on. In the October sample, **7.34%** of newly severe middlegame deficits ended in an immediate resignation, compared with **3.20%** on continuing turns. In endgames those numbers were **10.57%** and **4.03%**.

## What we counted

We replayed 89,571 rated standard games from the [Lichess CC0 database](https://database.lichess.org/). The first 16 MiB of September 2026 gave us 44,487 games for fitting. The first 16 MiB of October gave us 45,084 for comparison. These are two time slices at the start of a month. Early finishes, time zones, repeat players and the use of rated opponents can affect the mix. Games with a BOT title were excluded. We cannot verify every player's identity.

[Chess Digits](https://sites.google.com/view/patrick-coulombe-phd/articles/when-should-you-resign) studied how often players recover given an engine disadvantage. Our question is different. **Given a chance to play on, how often does a player resign right now?**

* Include normal and time-forfeit results, Bullet through Rapid, at least one minute initial time and clock comments on every move. Keep the main line. Mate, stalemate and other game-over positions provide no decision.
* After at least 20 plies, look at the player to move. Require both clocks to show at least ten seconds and a material deficit of seven or more. Count pawns as one, minors three, rooks five and queens nine. With both armies combined, an endgame has at most eight phase units (minor one, rook two, queen four). This matches the draw policy.
* “Continuing” means the same player was also that far behind two plies earlier, after the opening cutoff. A recovery and a fresh loss reset the decision. Include all qualifying turns, even in games that ultimately end by flag, draw, mate or comeback.
* Count a resignation only for a decisive normal result on the final nonterminal board when the losing player is to move. This is a PGN proxy. It excludes resignations during an opponent's turn and cannot distinguish every unusual termination.
* Of 24,690 qualifying September games, 5,463 ended in such a resignation. In October it was 5,478 of 25,079 (21.8%). The other games include players who later resigned outside our criteria.

## Probability per eligible decision

Each cell gives September → October. The adapter uses the exact September fractions. See [the table in code](../../lila-adapter/resignation.mjs).

| Speed | Middlegame, new | Middlegame, continuing | Endgame, new | Endgame, continuing |
|---|---:|---:|---:|---:|
| Bullet | 5.07 → 5.17% | 2.20 → 2.44% | 7.34 → 6.67% | 3.07 → 3.01% |
| Blitz | 8.12 → 8.69% | 3.95 → 3.61% | 11.79 → 11.89% | 4.71 → 4.48% |
| Rapid | 8.07 → 7.75% | 3.75 → 3.37% | 12.45 → 11.24% | 3.92 → 3.96% |

Applying those rates to the 110,676 October decisions gives **5.02% expected versus 4.95% observed** before tactical checks. Split by phase, it gives 4.83% versus 4.81% in middlegames and 5.35% versus 5.18% in endgames. Multiply each September fraction by the matching October row count and divide the sum by total turns. This measures calibration on recorded turns. It cannot predict final game totals after a bot deviates or plays past a recorded resignation.

## What changes in a game

A fresh random choice is fixed for each game side and ply. Repeated polls cannot keep rolling until the bot gives up. The decision uses its own seed domain. All direct human-versus-Maia Tempo seats can sometimes resign or play on, independent of playing speed. Background games, Arena, studies and old timing policies stay as before. The existing control classifier groups longer clocks with Rapid, an extrapolation for Classical.

The normal move is already available when the adapter considers resignation. Skip pending offers, takebacks and claimable draws. Only sampled candidates reach the same single Stockfish 19 worker slot as draw checks. Require at least depth 12, a score of −600 cp or worse from the bot's perspective, or forced mate against it. Stockfish uses the bundled small network for this time-sensitive check. The search targets depth 14 with a 400 ms engine budget and 1.2 second worker timeout. When busy, missing or inconclusive, continue playing. This work counts toward the existing delay. The round rechecks seat, turn, game state, clock expiry, ply and exact position. A resignation ends through the native finisher without recording a phantom move.

Limited-depth analysis can still miss a resource. The veto deliberately lowers actual resignation frequency. Rating was associated with different rates in October (4.34% below 1600, 5.85% at or above), but these groups also play different speeds and positions. We have no evidence here for a permanent “never resign” percentage or a calibrated per-player trait.

## Reproduce

Use Python with `chess==1.11.2` and the `zstd` command. From the repository root, use an empty temporary directory for the two small PGN prefixes. The partial zstd stream is deliberate. Verify the hashes before interpreting the results. The last incomplete game is discarded.

```sh
T=$(mktemp -d)
for m in 09 10; do
  curl -fLsS --range 0-16777215 --max-filesize 16777216 \
    "https://database.lichess.org/standard/lichess_db_standard_rated_2026-$m.pgn.zst" -o "$T/$m.zst"
  python docs/records/resignation-465.py "$T/$m.zst"
done
```

* September `5d1f99b2d9278d265c2fa39eeea7e26b57e1cdb96da997bf83518eded105743c`
* October `d94605f2c029181cfb44a2f6680de65fa24eb09f90ef3cc124802935432824e9`

Output includes event counts, then resignations, eligible decisions and percentage for each group. `False` means newly behind and `True` means continuing in the phase and speed rows. The two rating rows instead test whether the moving player was rated at least 1600.

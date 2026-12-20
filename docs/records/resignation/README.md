# When do people resign?

**Research preview** · [Study #465](https://github.com/Dash1971/mute-chess/issues/465) · [Bot policy #467](https://github.com/Dash1971/mute-chess/pull/467) · [Download the counts](decisions.csv)

A player who has just fallen seven points behind in an endgame is **2.6 times as likely to resign on that turn** as a player who was already that far behind on their previous turn. That’s the contrast we saw in October. It’s a reason to remember the previous position when deciding whether Maia should play on.

![October resignation rates per eligible turn. Middlegame 7.34% new and 3.20% continuing. Endgame 10.57% new and 4.03% continuing.](turns.svg)

The two endgame bars represent **759 of 7,182** new deficits and **1,348 of 33,483** continuing ones. In middlegames the counts were 2,008 of 27,361 and 1,363 of 42,650. A game can contribute many turns. Players willing to keep going contribute more of the later decisions, so these groups cannot tell us how a particular person changes their mind.

## What we counted

We replayed 89,571 rated standard games from the [Lichess CC0 database](https://database.lichess.org/). The first 16 MiB of September 2026 gave us 44,487 games for fitting. The first 16 MiB of October gave us 45,084 for comparison. These are two time slices at the start of a month. Early finishes, time zones, repeat players and the use of rated opponents can affect the mix. Games with a BOT title were excluded. We cannot verify every player's identity.

[Chess Digits](https://sites.google.com/view/patrick-coulombe-phd/articles/when-should-you-resign) studied how often players recover given an engine disadvantage. Our question is different. **Given a chance to play on, how often does a player resign right now?**

* Include normal and time-forfeit results, Bullet through Rapid, at least one minute initial time and clock comments on every move. Keep the main line. Mate, stalemate and other game-over positions provide no decision.
* After at least 20 plies, look at the player to move. Require both clocks to show at least ten seconds and a material deficit of seven or more. Count pawns as one, minors three, rooks five and queens nine. With both armies combined, an endgame has at most eight phase units (minor one, rook two, queen four). This matches the draw policy.
* “Continuing” means the same player was also that far behind two plies earlier, after the opening cutoff. A recovery and a fresh loss reset the decision. Include all qualifying turns, even in games that ultimately end by flag, draw, mate or comeback.
* Count a resignation only for a decisive normal result on the final nonterminal board when the losing player is to move. This is a PGN proxy. It excludes resignations during an opponent's turn and cannot distinguish every unusual termination.
* Of 24,690 qualifying September games, 5,463 ended in such a resignation. In October it was 5,478 of 25,079 (21.8%). The other games include players who later resigned outside our criteria.


## From measured rates to a bot decision

September supplied **12 probabilities**. For example, a new deficit in a Blitz endgame gets a chance of 461/3,911. If the player is still that far behind on their next turn, the chance becomes 832/17,649. We used the exact fractions, then compared them with October. The last column shows how often Stockfish confirmed a severe loss in a separate sample of October positions.

| Speed | Phase | Deficit | September | October | Confirmed |
|---|---|---|---:|---:|---:|
| Bullet | Middle | New | 5.07% | 5.17% | 12/30 |
| Bullet | Middle | Continuing | 2.20% | 2.44% | 23/30 |
| Bullet | End | New | 7.34% | 6.67% | 21/30 |
| Bullet | End | Continuing | 3.07% | 3.01% | 30/30 |
| Blitz | Middle | New | 8.12% | 8.69% | 13/30 |
| Blitz | Middle | Continuing | 3.95% | 3.61% | 26/30 |
| Blitz | End | New | 11.79% | 11.89% | 16/30 |
| Blitz | End | Continuing | 4.71% | 4.48% | 28/30 |
| Rapid | Middle | New | 8.07% | 7.75% | 18/30 |
| Rapid | Middle | Continuing | 3.75% | 3.37% | 25/30 |
| Rapid | End | New | 12.45% | 11.24% | 20/30 |
| Rapid | End | Continuing | 3.92% | 3.96% | 29/30 |

## How often would Maia actually resign?

| Phase | October turns | Human decisions | Model before check | Estimated after check |
|---|---:|---:|---:|---:|
| Middlegame | 70,011 | 4.81% | 4.83% | 3.00% |
| Endgame | 40,665 | 5.18% | 5.35% | 4.40% |
| Combined | 110,676 | 4.95% | 5.02% | 3.51% |

For each row in [decisions.csv](decisions.csv), multiply `sep_resignations / sep_turns` by `oct_turns`. For the checked estimate, multiply this contribution by `confirmed / sampled` too. Sum the contributions within each phase or overall and divide by the corresponding October turn count. Use `sum(oct_resignations) / sum(oct_turns)` for the observed baseline.

**The check deliberately keeps Maia playing more often.** Stockfish confirmed 117 of 180 middlegames and 144 of 180 endgames. Those 261 confirmations out of 360 have equal group sizes, while the estimate above weights each group by its frequency and probability. With only 30 examples per group, confirmation rates are approximate. A failed check may reflect the search budget or a genuine resource.

These are estimates on human positions, before other runtime safeguards. No bot game completion rate was measured. Playing past an actual resignation creates positions absent from the records. A useful next test would track completed bot games, missed resources and check availability before adjusting the probabilities.

## How the prototype works

1. **Check eligibility.** Only direct human games with Tempo timing, at least 60 seconds initially, both clocks at least ten seconds, Maia to move from ply 20 and no pending draw or takeback. The [position check](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/lila-adapter/maia_worker.py#L44) also skips claimable draws and a halfmove clock of 98 or more. Background games, Arenas, studies and previous timing policies are excluded.
2. **Pick a row.** Measure the deficit now and two plies earlier, after the cutoff. Use base seconds plus 40 increments. Below 180 seconds is Bullet, 180 to under 480 is Blitz, otherwise Rapid. Applying Rapid rates to Classical is an extrapolation. The bot’s timing personality doesn’t choose the row.
3. **Sample once per turn.** The [decision](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/lila-adapter/resignation.mjs) uses the first 48 bits of the hash of `resign-v1:seed:ply` divided by 2⁴⁸. Polls and restarts reuse the same game-side seed and ply. The random value is separate from move choice and timing. Only values below the fitted probability advance.
4. **Check the tactics.** A queen down with an immediate recapture can be a draw. The [worker](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/lila-adapter/draw-worker.mjs) runs Stockfish 19 small network, one thread, 16 MiB hash, targeting depth 14 within 400 ms. It requires an exact primary result at the latest depth of at least 12. Maia must face forced mate or score −600 centipawns or worse **from its own side**. The slot is shared with [draw offers](../../maia-draw-offers.md). A busy slot, missing result, error or worker timeout at 1.2 seconds leaves the ordinary move in place. Measured wall time was 490 ms at the median and 697 ms at the 90th percentile, including overhead.
5. **Finish safely.** [Turn scheduling](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/lila-adapter/server.mjs#L75) includes the search in the elapsed thinking time. The [native round](https://github.com/Dash1971/lila/blob/3a100eb3261209e835c88806d21b385ff5bcc2f9/modules/round/src/main/RoundAsyncActor.scala#L476) checks the game, seat, turn, expiry, ply and full position. A resignation goes through the normal game ending without adding a move.

October rates were 4.34% below a player rating of 1600 and 5.85% at or above it. The groups also differ in speed and positions. We didn’t fit a rating adjustment or assign permanent “never resign” personalities.

## Reproduce the study

Download the [pinned study script](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/docs/records/resignation-465.py) or use this snapshot. Use Python with `chess==1.11.2` and the `zstd` command. The last incomplete game in each compressed prefix is discarded. Confirm the two printed SHA-256 values before comparing results.

```sh
T=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/Dash1971/mute-chess/9e8e027879c0720df78f278e1ee2aa32069ce3c2/docs/records/resignation-465.py -o "$T/study.py"
for m in 09 10; do
  curl -fLsS --range 0-16777215 --max-filesize 16777216 \
    "https://database.lichess.org/standard/lichess_db_standard_rated_2026-$m.pgn.zst" -o "$T/$m.zst"
  python "$T/study.py" "$T/$m.zst"
done
python "$T/study.py" "$T/10.zst" "$T/positions.txt"
```

* September `5d1f99b2d9278d265c2fa39eeea7e26b57e1cdb96da997bf83518eded105743c`
* October `d94605f2c029181cfb44a2f6680de65fa24eb09f90ef3cc124802935432824e9`

Output includes event counts, then resignations, eligible decisions and percentage for each group. `False` means newly behind and `True` means continuing in the phase and speed rows. The two rating rows instead test whether the moving player was rated at least 1600.


The optional positions export uses seed 465 and keeps the 30 smallest random keys in each group. For the engine comparison, use the [same adapter snapshot](https://github.com/Dash1971/mute-chess/blob/9e8e027879c0720df78f278e1ee2aa32069ce3c2/lila-adapter/draw.mjs) with its pinned Stockfish web and NNUE assets installed. From its root, pass the FEN after the first three fields of each line to `confirmsLoss` serially.

```sh
node -e '
const { readFileSync } = require("node:fs")
import("./lila-adapter/draw.mjs").then(async ({ confirmsLoss }) => {
  const groups = {}
  for (const row of readFileSync(process.argv[1], "utf8").trim().split("\n")) {
    const [speed, phase, prior, ...fen] = row.split(" ")
    const key = [speed, phase, prior].join(" ")
    groups[key] = (groups[key] ?? 0) + Number(await confirmsLoss(fen.join(" ")))
  }
  console.table(groups)
})' "$T/positions.txt"
```

Machine speed affects search depth. The [recorded test results](https://github.com/Dash1971/mute-chess/issues/465#issuecomment-7888155677) include the sampled counts and isolated turn checks.

[Back to Mute Chess](../../../README.md)

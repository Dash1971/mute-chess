# Control-dependent Maia timing

## Tempo v1

**Pending release · [#460](https://github.com/Dash1971/mute-chess/issues/460).**
The strongest 500 bots (5%) play as soon as their moves are ready. Their
profiles show **Human timing off**. Prediction and network latency still apply.
The other 9,500 use human timing at their existing speed from Very Fast through
Very Slow. This applies to guests, signed-in players, background games and
Arenas. The first move on each side has no added wait. Later moves can also be
immediate, especially in Bullet. A player can flag during a long think.

The [fixed list](../lila-adapter/tempo-no-wait.json) ranks bots by the mean
of their Blitz and Rapid strengths in the November 1 catalog. We use
[measured ratings](data/catalog-2026-11-01/reference-perfs.json) for the
250 reference bots and the research-seeded ratings for the other 9,750.
Equal scores are ordered by ascending bot ID. The cutoff falls in a tie around
2,077. Live rating changes and the selected clock do not move a bot between
groups. The catalog test reconstructs the list from those inputs.

The worker reads legal probabilities before temperature or top-p filtering from
the same Maia prediction that chooses the move. It returns the legal move count,
entropy and remaining material. The adapter combines these with the position in
the game, the original control and the native clock at the start of the turn.
It applies speed once. Custom controls use the closest reference control by
estimated duration with a penalty for switching increment type.

Each side’s stored sampling seed yields separate timing draws for the game,
each five-move block and the individual turn. A retry with the same snapshot
reproduces the target without advancing move selection. Existing restart and
game adjudication rules still apply. The running clock accounts for time before
the poll. We subtract queue and prediction time and allow 50 ms for submission.
Tempo adds no percentage cap or last-moment reserve. A stale or expired turn
cannot earn an increment from the adapter. The native round owns the result.

The default admission policy is `tempo-v1`. New seats in the strongest group
freeze as `tempo-v1-no-wait`, so earlier games retain their original timing.
Both groups use the same clock deadlines and move selection. For the previous policy, set
`MAIA_TIMING=v4` on **both** the adapter (new games) and native app (profile
display). This restores the original per-bot on/off choices. Keep the roster
unchanged so prior v2, v3 and v4 snapshots still validate.

[Open Human Timing at a46bbb1](https://github.com/Dash1971/open-human-timing/tree/a46bbb13553588ed773b95ad7753d95ec8152a51)
provides `tempo.mjs`, `models/tempo.json` and `study/tempo/vectors.json`.
The adapter stores these as `tempo.mjs`, `tempo.json` and
`test/fixtures/tempo-v1.json`. Startup checks the table hash. Tests compare
all 1,608 vectors and pin the sampler hash.

[Timing measurements for this integration](records/tempo-460.md) ·
[Interactive research report](https://mobilemaia.org/research/tempo/)

<a id="lichess-ranges-for-new-policies-draft-not-deployed"></a>

<a id="lichess-ranges-for-new-policies"></a>

## Version 4 and Lichess ranges

[Issue #418](https://github.com/Dash1971/mute-chess/issues/418) corrects the
exact-preset matching inherited from Mobile Maia. Version 4
production snapshots use
`lognormal-lichess-controls-personality-v4`, following
[Mobile Maia Preview #290](https://github.com/Dash1971/maia-chess-android-preview/pull/290)
and [Lichess's categories](https://lichess.org/faq#time-controls):
estimated seconds = configured initial seconds + 40 × increment seconds.

| Estimated seconds | Base target, including inference | Final personality cap |
| --- | --- | --- |
| Below 180 | Half the base sample, capped at 3 seconds | 3 seconds |
| 180–479 | 75% of the base sample, capped at 4.5 seconds | 4.5 seconds |
| 480 or more | Original base sample | 9 seconds |

Thus 1+1, 2+0 and 2+1 use bullet pacing; 2+2, 3+0, 3+2, 5+0,
5+3 and 7+1 use blitz pacing; 7+2 and 8+0 use the default distribution.
Rapid and classical share that default distribution. A missing configured clock
retains the default for historical clockless contracts; no unsupported game
type or sub-minute starting clock is enabled by this change.

The same category selects the sampler scaling and all five style caps.
The rare pause is added before scaling, millisecond rounding stays unchanged,
and timing off consumes no random sample or added wait. Inference/queue elapsed
time and the low-clock wait limit remain unchanged. Native clocks, increments,
rating categories, bot personalities and move-sampling seeds are not changed.

Previously frozen v2/v3 policies retain their exact version hashes, old
control tiers, caps and inference inputs. Human-opponent conditioning and
automatic/Arena/study wrappers accept their original snapshots without rewriting
them. Newly frozen personality-bearing production snapshots receive v4. The
[November 30 verified deployment](records/release-2026-11-30.md) records its
activation; the [dated validation](records/timing-ranges418.md) retains the
pre-deployment compatibility and boundary results.

## Historical v2/v3 timing

Version 3 adds fixed per-bot timing on/off and five timing styles on top of these
control tiers. See [bot-population.md](bot-population.md) for the current settings
and migration behavior. The version-2 algorithm below remains supported for
previously frozen games.

Owner request #60, October 30, 2026. Port the complete Mobile Maia
`sampleHumanMoveTime` at `8563954429c2fb53ce0fe0e16c73c5d8a73ccfe0`, including its
#86 control tiers. The earlier adapter copied the lognormal base/rare-pause formula
but omitted the control-specific transformation.

| Configured control | Total target, including inference |
| --- | --- |
| 1+0 | Half the base sample, capped at 3 seconds |
| 2+1, 3+0, 3+2 | 75% of the base sample, capped at 4.5 seconds |
| Other controls, correspondence, unlimited | Original base sample |

Apply these transformations after the 6% rare pause and before millisecond
rounding, exactly as the Dart reference does. Initial time/increment come from
Lila's authoritative clock configuration, not remaining time. Preserve the
existing additional-wait cap: subtract inference/queue elapsed time from the total
target, spend no more than 5% of the current remaining clock less a 250ms reserve,
and never add a wait if the target has already elapsed.

Timing version `lognormal-mobile-controls-clock-cap-v2` and the frozen policy hash
change for new games. Bot identities, conditioning, temperature/top-p rules,
opening variety and the per-game sampling seed contract are unchanged. Preserve
older snapshots for audit; deployment requires no active games, including native
friend games. Never hot-swap a policy inside an active game.

The pinned GPL source, independent expected boundary vectors and license are in
`third-party/mobile-maia-timing`. Tests compare rare-pause thresholds, rounding,
all four fast controls and unscaled controls. Native qualification records target,
actual and inference durations separately; polling/network/CPU time can exceed a
target and must not be represented as artificial waiting.

# Will Maia accept my draw offer?

**Preview for Mute Chess** · [Draw offers #462](https://github.com/Dash1971/mute-chess/issues/462) · [Implementation #463](https://github.com/Dash1971/mute-chess/pull/463)

Offer a draw **on your turn** and leave the position on the board while Maia considers it. Your clock keeps running. If Maia accepts, the game ends in a draw by agreement. If it declines, play continues. Maia never initiates an offer.

## Is this an endgame?

Count the pieces **on both sides together**. Each queen counts as four, each rook as two and each knight or bishop as one. Ignore kings and pawns. Maia only considers an offer if the total is **eight or fewer**.

For example, two rooks each add up to eight. Add a single bishop and the total becomes nine, so Maia declines even if the position is equal. This counts how much is left on the board. A pawn still matters to the engine evaluating who stands better.

## Which positions qualify?

In an eligible endgame, Stockfish evaluates the position **from Maia’s point of view**. The boundary includes exactly +0.30 pawns. A forced mate overrides the numeric threshold.

| What Stockfish sees | Maia’s answer |
|---|---|
| Maia can force mate | Decline |
| Maia leads by 0.31 pawns | Decline |
| Maia leads by 0.30 pawns | Accept |
| Equal position, or Maia is worse | Accept |
| You can force mate | Accept |

This follows [Mobile Maia’s draw rule](https://github.com/Dash1971/maia-chess-android/blob/main/docs/LICHESS_DIFFERENCES.md#d21). Mute runs the check on its server. Different engine builds or search speeds can produce different answers near the boundary. The score stays private during play.

## What if I move or run low on time?

Offers on Maia’s turn are declined. Normal restrictions, including tournament rules and the time between offers, still apply. If you move, the offer expires or the clock runs out, a late answer cannot agree to a draw on the new board. A busy or unavailable engine, a failed search or a timeout results in a decline. Neither side gets extra time.

A **draw claim** under the repetition or fifty-move rules is separate. It doesn’t require Maia’s agreement. Human opponents still decide for themselves.

## Implementation notes

The [adapter](https://github.com/Dash1971/mute-chess/blob/250f47aeaac682a37166bc28794c3a1d7a1697c8/lila-adapter/draw.mjs) uses the bundled [Stockfish 19 worker](https://github.com/Dash1971/mute-chess/blob/250f47aeaac682a37166bc28794c3a1d7a1697c8/lila-adapter/draw-worker.mjs) for eligible offers. It runs one search at a time, one thread, 64 MiB hash, two lines, depth 16 or 1.5 seconds and a 3.3-second worker timeout. The engine reports scores for the side to move, which is the human. An exact score of at least −30 centipawns for the human passes. It uses the best line of the last complete pair, falling back to an exact primary line if necessary. The [native round](https://github.com/Dash1971/lila/pull/25) rechecks the offer, player, ply, position and clock before acting.

[Back to Mute Chess](../README.md) · [How Maia decides whether to resign](records/resignation/README.md)

# Drag continuity · #464

The [Chess.com description](https://support.chess.com/en/articles/8562432-what-are-pre-moves-and-how-do-they-work) describes queued moves executing immediately on the opponent’s reply. The goal here is to keep the visible piece where the player already dropped it. This comparison uses published behavior. The frame measurements below are from Mute only.

Test in an isolated Chrome page with the round controller, Chessground, 512 px board, 250 ms animation and stubbed external services. Enable stacked premoves. On the opponent’s turn drag g1–f3–g5 as White, or g8–f6–g4 as Black. Sample the moving knight’s bounding box center each animation frame for 300 ms after each release.

* Before, the mouse drop on f3 at (352,352) returned to (416,480) on g1 and slid to f3 again. The repeat and mirrored drags showed the same reversal.
* With the fix, mouse and emulated touch held the destination across every sampled frame for both drops in both orientations. The second drop stayed at (416,224) for White and (96,224) for Black.
* The round tests also check deferred callbacks, click animation and existing queue/clock behavior. These measurements exclude network latency and physical touch devices.

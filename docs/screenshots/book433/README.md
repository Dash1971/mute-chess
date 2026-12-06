# Book review component previews

Captured automatically in headless Google Chrome on December 6, 2026, from
native source `e979e47cfb7bbc9b1075426dda8fe343e0582565` (tree `5acdc6acf620afb97616b9b00a1238bab12b3be0`).
These are mockups assembled from the implemented native components, not
screenshots of a deployed release or proof of a live full-game engine review.

The browser renders the actual `renderMoveNodes()`, `bookDetails()`,
`annotationShapes()` and Chessground board with the built native CSS and native
locale JavaScript. The surrounding comparison page supplies a fixed board/tree
layout. It uses the real opening table and this legal line:

`1. e4 e5 2. Nf3 Nc6 3. Nc3 Nf6 4. Bc4 Nxe4 5. Nxe4 d5 6. Bd3`.

The before-panel Brilliant on `4...Nxe4` and the Dubious on `6.Bd3` are explicit
fixture grades. They illustrate precedence and the boundary, not newly measured
classifier outputs. The after panel derives Book from the real opening table:
all ten moves through `5...d5` receive Book, including the two intervening unnamed
positions. The eleventh ply retains its fixture grade.

- [Desktop comparison](desktop.png): before and after at 1200px.
- [Mobile comparison](mobile.png): before and after at 390px.
- [After the Book boundary](after-book.png): normal grading resumes.
- [Japanese mobile view](japanese-mobile.png): native `定跡` label.
- [Browser check results](browser-checks.json): all ten supported locale bundles;
  ten accessible Book icons per line, translated names/help, no detail/page
  overflow at 390px, and no JavaScript page errors. English was also captured at
  1200px. Selection updates both boards and the selected-move detail.

The preview ran on a task-owned loopback HTTP server over an SSH tunnel. It did
not start or modify the application, adapter, database or public host. The
existing staging midnight timer was confirmed enabled and active. The temporary
server and tunnel were stopped after capture. No human manual testing is claimed.

## Approved classifier summary

The summary follow-up uses native commit `491c1475dd0b4735749fef6c64be9d82fa99c62a`
(tree `100e7a6f38d8f93294cc96ce80b00db716617c95`). These captures render the actual
`roundTraining` summary, native CSS/icon font, native locale bundle and
`NoSweatAnalysis.jumpToBook()` navigation method. The fixture supplies the same
legal fork-trick line with ten Book moves (five per player), a Dubious grade on
`6.Bd3`, and explicit example accuracy/ACPL values. These metrics and the later
grade are fixtures, not fresh engine measurements.

- [Desktop summary](summary-desktop.png).
- [Mobile summary](summary-mobile.png).
- [Japanese mobile summary](summary-japanese-mobile.png).
- [Summary browser checks](summary-browser-checks.json): all ten locales at
  736px, 390px and 320px; aligned labels and matching Book/grade row spacing;
  white navigation `1,3,5,7,9,1` and black navigation `2,4,6,8,10,2`;
  localized count actions; zero counts disabled after review is cleared;
  no extra footer, overflow or JavaScript page errors.

The ordinary native accuracy/ACPL rows and Learn from your mistakes button are
retained. No duplicate Book-count footer or move-list footer is added. The
loopback preview server and tunnel were stopped after capture; the task-owned
source/build output was removed after archiving compact evidence.


## Reference tan on private staging

[Current Book summary](reference-tan-summary.png) was captured automatically in
Chrome from native `7c4452c78e8fa9336ef5c84cf8ee0607cdbd7587` (tree
`cba9b50cd98ee35d6993fbfca20875be131e2c92`) on December 6, 2026.
The Book label, counts and board badge use `#D5A47D`, matched to the owner's
Chess.com reference. Earlier captures above retain their original colors and
source identities.

This capture follows a fresh native browser engine review of the same legal
fork-trick line, rather than fixture metrics. Both counts were five and clicking
each selected that side's first Book move. Computed label/count RGB and actual
board SVG fill were checked; there were no JavaScript page errors. This is
private staging, not a public release. Its existing midnight cutoff remains
December 7, 2026 at 00:00 Asia/Tokyo.

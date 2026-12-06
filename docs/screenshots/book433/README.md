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

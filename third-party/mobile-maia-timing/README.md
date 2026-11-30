# Mobile Maia timing reference

Unmodified GPL-3.0 source and independent Dart test vectors from
Dash1971/maia-chess-android-preview at
`8563954429c2fb53ce0fe0e16c73c5d8a73ccfe0`:
`lib/src/human_timing.dart` and `test/human_timing_test.dart`.

Frozen v2/v3 adapter policies port this function, including control-specific scaling after
the rare pause: 1+0 halves/caps at 3 seconds; 2+1, 3+0 and 3+2 use 75%/4.5 seconds.
Other controls retain the original distribution. The input is the configured
initial time and increment, never the remaining clock. Inference consumes the total
target; our additional low-clock waiting cap remains separately documented.
The draft v4 range correction follows Mobile Maia Preview
[#290](https://github.com/Dash1971/maia-chess-android-preview/pull/290), source
`e5049743185516cfc3591891883b9e0b967827ad`, under the same GPL-3.0 license.
It keeps the distribution and replaces exact-preset matching with Lichess's
initial-seconds + 40 × increment ranges. See [timing behavior](../../docs/bot-timing.md).
These historical Dart files remain unmodified; this Mute change does not modify
Mobile Maia application code or releases.

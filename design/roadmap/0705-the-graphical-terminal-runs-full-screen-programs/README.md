# The graphical terminal runs full-screen programs: the appendices to milestone 705

[Milestone 705 (the graphical terminal runs full-screen programs)](../0705-the-graphical-terminal-runs-full-screen-programs.md)
carries the status, the options and the ruling. This directory carries the record its prose budget
has no room for.

§343 (libghostty-vt is the display terminal's engine) holds the ruling in force: libghostty-vt replaces `video_terminal` on its condition. The display terminal leaves for `nifeos/display-terminal`; the compositor and the display and keyboard drivers leave for `nifeos/display`. The appendices keep the October 2026 measurements behind that decision.

- [`census.md`](census.md): the escape sequences vim, `less` and `top` send, and the replay that
  found `less`'s backward scroll broken.
- [`conformance.md`](conformance.md): vttest against the candidate engines.
- [`engine-options.md`](engine-options.md): options A to E in full, read in October 2026.
- [`option-f.md`](option-f.md) and [`option-g.md`](option-g.md): options F and G, measured.
- [`option-g-upkeep.md`](option-g-upkeep.md): what option G would cost to keep up.
- [`engine-plan.md`](engine-plan.md): the cancelled build plan for option A, step by step, with the rulings on it.
- [`program-census.md`](program-census.md): ten programs measured for the plan, and vttest screen
  by screen.
- [`engine-matrix.md`](engine-matrix.md): six reference engines read against the plan's feature
  list.
- [`prior-art-redox.md`](prior-art-redox.md): Redox's own engine, `ransid`, why it stalled, and
  what replaced it.

*Name: provisional. The directory follows §212 (a prose budget)'s siting default,
`design/roadmap/X/` beside `design/roadmap/X.md`. calef names directories.*

- `engine-plan`, `program-census`, `engine-matrix`, `prior-art-redox` Name: provisional, minted 2026-10-21 (UTC) by
  the lane that wrote them. calef names files.

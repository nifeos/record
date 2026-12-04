---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: 1223, 1224
decision_dependencies: 46, unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1226. `reedline` and `crossterm` run on nife

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `reedline` and `crossterm`, taken from upstream. The measured alternative is growing
`partsfoundry/line_editor` to their size, which is not a goal.

## What it builds

Both crates on nife's `std`, pinned, with the smallest arm nife needs. The measured port, on
`nifeos/nife@40cae0fbf5`, added 123 lines to `crossterm`, 26 to `reedline` and 127 to nife's `std`
and its build. It used a fixed window size and a read-ahead thread, which milestones 1223 (a `std`
program holds a terminal) and 1224 (a terminal read that ends at a time) replace.

## The ruling this asks for

§46 (thin primitives, whole subsystems and everything in between) has the architect rule on each
shipped third-party crate. Measured 2026-12-04 (UTC): 16 crate names new to nife, in a tree of 33
packages.

- Safety argument: the unsafe uses counted were 340 in `memchr`, 302 in `lock_api`, 146 in
  `parking_lot_core` and 88 in `parking_lot`. How many carry a safety comment was not measured.
- Proofs or tests that match: not measured.
- Three architectures: built for aarch64 only.
- Maintained: `reedline`'s last push was 2026-12-03 and `crossterm`'s last commit 2026-11-13.
- Licenses compare clean with `deny.toml`; `cargo deny` was not run.

`crossterm` probably needs a carried fork. The `reedline` arm could go upstream, which the
architect approves with its exact text. Neither project states a policy on submissions written with
an agent; `nushell`, whose maintainers own `reedline`, discourages them.

## Done when

1. The record holds the ruling, and any crate short of the bar has an entry in
   `notes/third-party-dependency-debt.md`.
2. Both build on aarch64, riscv64 and x86_64 at pinned versions, and `script/supply-chain` passes.
3. Under QEMU on all three, a `std` program edits a line with history search, a menu, hints and
   highlighting, with no thread that reads ahead. At a terminal that never answers a cursor query it
   gets a prompt within half a second.
4. Editing a line longer than the window leaves the display correct, at two window sizes.
5. A carried fork has a recorded upstream revision, diff and rule for updating it.

## BUGS

- The measurement ran on aarch64 under QEMU only, and a key's last byte reached the screen in
  21.0 ms against 4.1 ms for `swish`.
- `reedline` sends `\r\n`, which the terminal server's raw mode turned into `\r\r\n`.

## Index row

The third-party line editor `reedline`, and `crossterm` under it, pinned and running on nife's
`std` on all three architectures.

# P1 and P2: before and after the first release

An appendix to [the milestone](../1322-jh7110-watchdog-outside-review.md), whose item form, effort
scale and doors this follows.

## P1: before 0.1.0

2. `discover` takes a node whose `status` is `disabled`. `find_compatible` does not filter on
   status, and none of the three fixtures has a status property. A board tree that disables the
   watchdog, because firmware owns it for example, still yields one, and a caller that arms it
   resets the board without warning. Fix: skip a node whose status is neither `okay` nor `ok`, and
   add a fixture with a disabled node. S. Two-way.

3. `discover` answers with an error of another crate and a `None` of three causes. This is the
   design fork under "Open decisions" in
   [the milestone](../1322-jh7110-watchdog-outside-review.md#open-decisions). M. One-way at
   publish.

4. `load_for` answers `Option` for two causes: a timeout of zero, and one too large for the
   counter. §329 (one error convention for the library crates) reserves `Option` in rule 1 for an
   absence with one cause, and the caller cannot tell which it met. Fix: return `Result` with a
   small error enum of the crate. S. Two-way.

5. Names for the release names round, against [the naming rules](../../naming.md):
   - register offsets without `_REGISTER`: `LOAD`, `VALUE`, `CONTROL`, `INTERRUPT_CLEAR` and
     `LOCK`;
   - `WINDOW_USED` has no `_BYTES`;
   - `Discovered::base`, which the review proposes to call `base_physical_address`.

   Two phrases in the documentation speak for nife, not for a stranger. The documentation of
   `reset_after_tenths` says "for the banner", and that of `measured_hertz` says "the kernel's own
   timer". Fix: bring the names to the names round at the first publish (step 16 of
   [the crate move](../../../notes/crate-move.md)), and restate the two phrases. S. One-way at
   publish.

## P2: may follow 0.1.0

6. Types of `device_tree_blob` and `jh7110_clock_and_reset`, both at 0.x, appear in the public
   signatures. Under §329 rule 3 that blocks 1.0. Fix: revisit at 1.0.

7. No `unsafe_code = "forbid"` lint holds the crate to its claim of no unsafe code, and no fuzz
   target feeds `discover` arbitrary blob bytes. Fix: add both. S. Two-way.

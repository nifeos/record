# P1 and P2: before and after the first release

An appendix to [the milestone](../1321-jh7110-audio-output-outside-review.md), whose item form,
effort scale and doors this follows.

## P1: before 0.1.0

3. `ChainError` in `src/direct_memory_access.rs` has no `Display`, no `core::error::Error` and no
   `#[non_exhaustive]`, against rules 2 and 4 of §329 (one error convention for the library
   crates). Its `OutsideRegion` variant covers two causes: a range outside the region, and
   descriptors that overlap the ring. A caller cannot use `?` into its own error type, and cannot
   tell an overlap from a range fault. Fix: add the two implementations, give the overlap its own
   variant, and mark the enum `#[non_exhaustive]`. S. Two-way.

4. `converter::control_word` and `ring::adjust` answer `Option` for refusals with more than one
   cause, which §329 rule 1 reserves for an absence with one cause. The caller cannot tell why the
   crate refused. Fix: return `Result` with error enums of the crate. S. Two-way.

5. Arithmetic on inputs a caller supplies goes unchecked. Probe tests reproduced each case.
   - `sample_rate_hertz(u64::MAX, d)` panics in a debug build and returns 0 in a release build.
   - `channel_enable(64)` panics in a debug build and returns 257 in a release build. Nothing
     checks a channel against `CHANNELS`, which is 4.
   - `Ring::new` over a `Geometry` of zero blocks of zero frames, then `write(1)`, divides by zero
     in both builds.
   - `ring_frames` overflows `u32` for a `Geometry` of 65,536 blocks of 65,536 frames.
   - `adjust` with a rate of 0 returns a geometry of one block of two frames.
   - `LoopingChain::descriptor(u32::MAX)` overflows on `index + 1`. In a release build with three
     blocks it returns a descriptor that links back to itself at index 0.

   A driver that passes a client's geometry or channel through without checks of its own then
   panics, or programs the wrong channel or block. Fix: validate in the constructors, with the
   fields of `Geometry` private or built through a checked constructor. Use checked or saturating
   arithmetic, and refuse a channel at or above `CHANNELS`. M. Two-way.

6. Validate descriptor fields at construction. `Descriptor` in `src/direct_memory_access.rs` has
   public fields, and `Descriptor::words` computes `items - 1` on an invariant those fields do not
   enforce. A `Descriptor` built field by field need not meet it. Fix: make the fields private, so
   that only `LoopingChain::descriptor` or a checked constructor builds one. S. Two-way.

7. `converter::pin_routing` hard-codes one board's pads, and `converter::control_word` hard-codes
   the duty cycle. This is the design fork under "Open decisions" in
   [the milestone](../1321-jh7110-audio-output-outside-review.md#open-decisions). S. One-way at
   publish.

8. The documentation uses the terms of a contract the crate does not define: OPEN, WRITE, START,
   STOP, POSITION and "the contract". They appear in the crate root's documentation, through the
   `ring` module and its `Ring` methods, and in one comment of `src/direct_memory_access.rs`. A
   stranger cannot tell which contract the text means. Fix: restate each in the crate's own terms.
   S. Two-way.

9. Mutation testing leaves gaps the tests should close.
   - In `LoopingChain::descriptor`, `index + 1` mutated to `index - 1` survives, so no test checks a
     chain of three or more blocks.
   - About ten boundary mutants survive, where `<` becomes `<=` or `>` becomes `>=`: in `adjust`,
     `Ring::write`, `enter_flight` and `saturate` of `src/ring.rs`.
   - In `converter::nearest_divider`, `+=` mutated to `*=` survives.

   A chain linked backwards, or an error at a limit, would pass the tests. Fix: add a test of a
   three-block chain and tests at each boundary, and list the equivalent survivors in
   `.github/mutants-exempts`, each with its reason. M. Two-way.

10. Names for the release names round, against [the naming rules](../../naming.md):
    - register offsets without `_REGISTER`: `SAMPLE_PORT`, `CONTROL`, `CONFIGURATION`,
      `CHANNEL_ENABLE`, `RESET`, `PIN_OUTPUT_ENABLE`, `PIN_OUTPUT_SELECT`, and the `channel_*`
      functions;
    - `channel_source_physical_address` returns an offset (`0x100`), not an address;
    - `INTERRUPT_ERRORS` is a mask without `_MASK`;
    - `Placement.first` is an unnamed `(u32, u32)`;
    - the crate itself uses neither `RESET` nor `IDLE_WAIT_MICROSECONDS`.

    Fix: bring the list to the names round at the first publish (step 16 of
    [the crate move](../../../notes/crate-move.md)). S. One-way at publish.

11. `#[non_exhaustive]` for `DutyCycle`, `ChainError`, `Limits`, `Placement` and `Finished` needs a
    ruling at step 16. XS. One-way at publish.

## P2: may follow 0.1.0

12. The manifest says the crate has no unsafe code, and no `unsafe_code = "forbid"` lint holds it
    to that. Fix: add the lint. XS. Two-way.

13. `categories` lacks `no-std::no-alloc`, though the crate needs no allocator. Fix: add it. XS.
    Two-way.

14. No fuzz target exists. Fix: add one that drives the `Ring` state machine with a random sequence
    of calls. S. Two-way.

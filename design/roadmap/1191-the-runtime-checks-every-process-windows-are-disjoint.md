---
status: NOT-STARTED
raised: 2026-11-30
milestone_dependencies: 1153
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1191. The runtime crate checks that every process's windows are disjoint

*(The number, title and slug are provisional. The branch that wrote this block is
`lane/1153-fold-recorded`.)*

Raised 2026-11-30 (UTC). [Milestone 1153 (the address-space layout review)](1153-address-space-layout-release-review.md)
folded the user address-space layout into `moho_abi::layout`. The fold gave the layout
`assert_disjoint`, a `const fn` that stops the build when two windows overlap. It also gave
`RESERVED_WINDOWS`, the windows every process gets unasked. Nothing yet requires a program to call
the check.

The purpose: the runtime crate makes the check compulsory. Every process's window list must pass
`assert_disjoint` in a `const`. That list holds the reserved windows and each window the runtime
places. A program that places two windows over the same pages then fails to build.

Why a stranger would want it: an author who adds a window learns at build time that it collides
with the startup page or the initial ramdisk. Otherwise the author finds a corrupted mapping at
run time.

## Scope

Reuse: none exists; searched crates.io for a window-overlap check at program build time and found
only range types that test overlap at run time. `moho_abi::layout::assert_disjoint` is the check.

Effort: S. The runtime crate (`user_mode_runtime`) builds one list from `RESERVED_WINDOWS` and
its own windows and asserts it disjoint; the callers moved in nifeos/nife#4239 already use
`moho_abi::layout`. No layout number changes, so `moho_abi`'s `VERSION` stays as it is.

## Done when

1. The runtime crate holds one `const` assertion over `RESERVED_WINDOWS` and every window it
   places, and the build of each program in the first cut passes it.
2. A test shows that a list with one overlapping window stops the build, in the way the layout's
   own tests show it for `assert_disjoint`.

## Index row

The runtime crate asserts, at build time, that every process's windows (the ones every process
gets and the ones the runtime places) are disjoint, using the layout's `assert_disjoint`, so an
overlapping window stops the build instead of corrupting a mapping.

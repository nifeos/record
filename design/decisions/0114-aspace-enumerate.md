---
status: DECIDED
raised: 2026-08-23
decided: 2026-08-23
ratified_by: calef
---

# 114. `pmap` gets its listing: `ENUMERATE` extends to the address-space object

calef, 2026-08-23, approving milestone 126 (who else is running, and who is allowed to ask)'s `pmap` fork on the recommendation
below: *"Yes, pmap first."*

## The question

Milestone 126's gate named one open decision blocking `pmap`. The decision is whether
`Rights::ENUMERATE` extends to the address-space object (`Aspace`, renamed `AddressSpace` by
DECISIONS §113 (eleven kernel object and identifier names)), the same way it already extends to
`Endpoint`/`Rendezvous` for `ps`/`pgrep`'s survey.

## The decision

**Yes.** A new method on the address-space object, gated by `Rights::ENUMERATE`, lists what is
mapped without granting the ability to map or unmap. `pmap` is built against it.

## Why this was not really a live fork

The call site has been waiting for exactly this since the object was created.
`kernel/src/system_call.rs`'s `RETYPE_OBJ` handler for `ASPACE` carries a comment written when the
object was first built: "`Aspace` does not consult `ENUMERATE` today and is expected to when `pmap`
is built." Every address-space object already receives `Rights::ALL` at creation (the same invariant
`Endpoint`/`Rendezvous` uses). So the bit has been present and unused the whole time; nothing is
retrofitted.

The analogous case is already built and proven. `Endpoint::SURVEY` (milestone 126's first stratum,
2026-08-16) gates on `Rights::ENUMERATE` and adds no new system call number. Three Kani harnesses hold
the property that the domain a monitor sees and the domain a supervisor may collect from cannot
diverge. This is the same shape one object type over: read a mapping without being able to change
it.

Cost and reversibility, per the six-questions framework. There is no new right, no new system call
number, and no wire commitment two programs already depend on. A new method on an existing object
type is exactly what CLAUDE.md's system-call-surface rule calls fine to add within the established
capability model. Fully reversible if it turns out wrong.

**One real cost the first pass at this decision missed, caught rereading `notes/process-view.md`
before writing this up rather than after.** Every address-space capability minted since 2026-08-17
already carries `ENUMERATE`, because of the `Rights::ALL`-on-creation invariant `Endpoint` also
uses. Consider every existing holder of a delegated (not self-created) address-space capability that
happened to keep `ENUMERATE`, because nobody had a reason to strip a bit that did nothing yet. The
day the new method starts consulting the bit, each such holder gains a real new power nobody
assessed at delegation time. This is not hypothetical. The milestone's own first stratum already
found and fixed the identical shape once (a `ps` riding on `READ` could reap, because `READ` covered
a right nobody had separated out yet). Whoever builds `pmap` audits existing address-space
delegation sites before the method ships. They narrow any that should not carry `ENUMERATE`, the
same way the `READ`/`ENUMERATE` split was applied retroactively for `Endpoint`. This does not change
the decision; it changes what "built" requires to be true before the method goes live.

## What this does not decide

The exact method name and wire shape (mirroring `SURVEY`'s shape is the expectation, not a
requirement) is left to whoever builds `pmap`. That builder records the new method's semantics in
`design/decisions/` per the standing rule for new methods within the established model.

## What it unblocks

Milestone 126's `pmap`, the second of its four still-blocked view programs (`pmap`, `top`, `pwdx`,
`w`). `top` (per-thread CPU accounting), `pwdx` and `w` (a process display name) remain blocked on
work this decision does not touch.

## Addendum, 2026-12-10: the cursor is a user address

Ruled on nifeos/nife#4686, 2026-12-10 (UTC), and built as milestone 1248 (LIST's cursor is a user address). This replaces the
2026-10-06 addendum, which gave a foreign cursor `BadPointer`; a cursor can no longer be foreign.

- `LIST`'s cursor is a user virtual address. A call answers the first page mapped at or above it,
  read from the space's page tables, so the listing shows every page the space maps: a program's own
  image, stack and startup page as well as what `MAP_INTO` mapped. Answers come in rising address order.
- `LIST` refuses a misaligned cursor, or one past the user half, with `InvalidArgument` (§325 (the error vocabulary the services speak on the wire)). Any
  page-aligned user address, the user half's end included, is a valid place to resume.
- One call examines a fixed number of page-table entries. When they run out before a mapped page,
  it answers `UNMAPPED_GAP` and the address to resume at: the space maps nothing below it. The number is
  not published.
- A dead space still answers `DONE`.

The log cursor it replaces named a slot in the kernel's mapping log. One call cost as much as the
space's log was long, nothing detected a slot reused between two calls, and a page mapped without a
log record never appeared. OpenBSD's `sysctl(KERN_PROC_VMMAP)` resumes from a
caller-supplied start address the same way.

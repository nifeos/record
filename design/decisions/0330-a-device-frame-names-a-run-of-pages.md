---
status: PROPOSED
raised: 2026-11-28
---

# 330. A `DeviceFrame` names a run of pages, and a take-back takes the whole window

*(Section number provisional until the merge queue lands it.)*

Raised by milestone 811 (the boot services leave the kernel: the kernel starts only the
progenitor), whose fork 2 calef ruled on 2026-10-07 (UTC): `DeviceFrame` gains a page count, as
§102 (a Frame names a run of pages) gave `PageFrame` one, and the new semantics owe a record here.
The code is nifeos/nife#4178.

What is blocked: milestone 811's xHCI step, which hands a keyboard driver a register window of
about a dozen contiguous pages. Without a count that is a dozen capabilities in a 64-slot table.

## What a `DeviceFrame` is, and what changes

A `DeviceFrame` is the authority to map a device's registers with device memory attributes
(uncacheable, unreordered). Only the kernel mints one, once per device, at boot; no method mints,
splits or narrows one. A program uses it two ways. `AddressSpace::MAP_INTO` maps it into a space,
and `PageFrame::REVOKE` on it is the take-back of §41 (the endpoint is the broker, and a device is
revoked by taking it back): every other holder loses the device and the invoker keeps it.

The object becomes `DeviceFrame(base, count)`, with `count` a `NonZeroU64` for `PageFrame`'s
reason. A one-page frame is a count of 1, and every existing caller still mints one page.

- **`MAP_INTO` maps the whole run**, page `k` at `va + k` pages, all or none, through the loop and
  the bounds check `PageFrame` runs already use.
- **A grant or an IPC transfer carries the count**, because both copy the capability whole.
- **The take-back unmaps every page of the run** from every space except the invoker's.
- **No IOMMU path reads a `DeviceFrame`.** The IOMMU confines a device's DMA, which is `PageFrame`
  memory; its registers are not DMA.

## Is the system call surface or a wire format touched

No. No call number, method number, argument or error changes, and userspace never reads a
capability's payload, so no word layout a program sees moves. The kernel's `Object` stays 24 bytes,
since `PageFrame` was already its widest variant. What a program can observe is new behavior on a
value it could not hold before: a `MAP_INTO` of a multi-page device frame maps several pages, and
refuses `BadPointer` when the run would leave the user half. `moho_abi`'s doc for
`page_frame::REVOKE` says "the page" and would read "the run".

## The one open question: which copies a take-back deletes

Today a take-back deletes every other `DeviceFrame` *equal* to the invoker's. With one page per
frame, equal and overlapping were the same thing. With runs they differ: a one-page capability
inside a three-page window is not equal to the window.

**Recommended, A: delete every other holder's `DeviceFrame` that overlaps the run.** The take-back's
whole promise is §41's "afterwards exactly one process can reach the registers". Equality breaks
that promise for any narrower or offset copy of the same registers. Overlap is what reclamation
already does for `PageFrame` (the overlapping sweep before a region is destroyed). The cost is one
interval test per slot instead of one comparison, which no benchmark can see. Its limit, recorded as
a `BUGS` line beside the code: a deleted capability whose run reaches past the invoker's keeps its
mappings of the pages outside. Nothing builds that case today, since the kernel mints no two
overlapping device frames and no method mints one.

**B: delete only equal copies**, as `PageFrame::REVOKE` does under §132 (what `PageFrame::REVOKE`
owes an overlapping run). §132 chose equality because two overlapping `PageFrame` runs are two
lenders of shared memory, and revoking one lender must not cut the other. A device has one owner
by design, so that reason does not carry over, and B would leave a second owner alive in exactly
the case the take-back exists for.

**C: delete overlapping copies and also unmap every page those copies named.** It closes A's
`BUGS` line, but it can unmap a page that a third, surviving capability mapped, which is a wrong
removal rather than a missed one. It buys nothing until something mints overlapping device frames.

This tree's analogue is the reclamation sweep, which uses overlap. seL4 has no take-back: a device
untyped is revoked by `Untyped_Revoke` over its derivation tree, which reaches every derived frame
whatever its size (recalled, not reread). Both options cost the same work; A is not chosen for
effort. It is reversible: the sweep is one predicate, and no program yet holds a multi-page device
frame.

## What happens if the answer is B

The predicate changes to equality, the `BUGS` line goes, and the test's assertion that a one-page
copy inside the run dies on the take-back flips. Milestone 811's xHCI step is unaffected either way.

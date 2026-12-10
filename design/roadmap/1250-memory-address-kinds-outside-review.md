---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 200
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1250. `memory_address_kinds`: an outside review before its first release

The number, title and slug are provisional. The branch that wrote this block is
`lane/1250-memory-address-kinds-outside-review`, and the block answers
[nifeos/record#499](https://github.com/nifeos/record/issues/499).

`memory_address_kinds` is step 24 of
[journey 5](../journeys/05-crates-released-on-their-own.md), and condition 1 of
[the publishing rule](../../notes/first-publish.md) needs its outside review milestone closed. Every
other crate that may publish has one, milestones 1048 to 1113. This block is that milestone for
`memory_address_kinds`. It holds the brief the review runs under. The review's output then becomes
this block, in the form its siblings take: the title of milestone 1111 (`usb`: what an outside
maintainer would fix before its first release), and a `## Finding status` list that
`script/review-status` reads.

The review waits for milestone 200 (a virtual address and a physical address stop being the same
type). That milestone wrote the crate and has yet to build the types into `moho_abi`, the page
contracts and the five driver crates. The signatures that take a type crate decide its worth: 200's
BUGS section says a newtype that every consumer unwraps at once is worse than nothing. So the review
reads the crate as built and its consumers as converted, and not the crate alone.

Reuse: step 11a of [the crate move](../../notes/crate-move.md) (the outside review), whose scope and
safeguards this block takes whole. The review also uses the template `partsfoundry/crate-workflows`
and its gates, the crate's own tests, Kani harnesses and falsification patches, the crate's
`docs/compared-crates.toml`, and the prior-art section of milestone 200. No new tool.

## Goal

A stranger who finds `memory_address_kinds` on crates.io can tell in one screen what the three
types are, why there are three and not two, and what each one leaves out on purpose. That stranger
can build, test, prove and falsify the crate from its README alone. Nothing one-way ships that a
later release must take back: no name, no layout and no trait that the best crates and kernels in
this space would refuse.

## Before the review

- The crate has no review package. `notes/crate-reviews/` holds no `memory-address-kinds.md`, and
  [the index](../../notes/crate-reviews.md) has no row for it. The baseline the review reads instead
  is milestone 200's [names](0200-address-kinds-are-types.md#the-names-ratified-2026-08-31) and
  [decisions](0200-address-kinds-are-types.md#decisions). The review leaves those closed: the three
  type names (ratified 2026-08-31 UTC), the crate's name, where it lives, and what each type
  carries and omits (ruled 2026-11-30 UTC). A finding may still bring evidence against one of them
  as a door for the architect, and says so in its door.
- The reviewer is a fresh lane on the most capable model available. It is never the lane that wrote
  the crate, and never a lane of milestone 200.

## The reviewers' brief

The scope is step 11a's, whole. It covers public API and names, correctness and soundness, proofs
and their falsification patches, and tests and mutation results. It also covers the README read as
a stranger would, Cargo metadata and the template's workflow wiring, the `no_std` posture and
performance, and prior art. The review changes nothing in the crate repository. Three things are particular to this crate.

1. Judge the interface against the best in its space, not against nife's needs. A crate serves
   strangers. For every public item the review asks one question. Would a kernel, a hypervisor, a
   bootloader or a driver that someone else wrote choose this shape over the strongest existing one? That
   nife's call sites happen to need an item is no argument that the crate should carry it.
2. Read the consumers as well as the crate. For each consumer milestone 200 converts
   (`moho_abi`'s wrappers and `moho_abi::layout`, the five driver crates, and in nife the mapping
   core and the system call entry), the review says whether the value stays wrapped across the
   seam, or whether the consumer unwraps it at once and so the type protects nothing. A count of `.get()` calls at each seam is
   the evidence.
3. Read the prior art at source. For each subject the strongest of OpenBSD, FreeBSD and NetBSD is
   the model, with the reason it is the strongest, and the review shows the others where they differ.
   Linux is a cross-check only. The list below names where to start; it is not the review's
   finding, and the review corrects it where the source disagrees.

### Prior art to read

Typed addresses have three subjects here, and each has its strongest source.

- Physical and virtual addresses in the memory system. OpenBSD's `paddr_t` and `vaddr_t`, the
  types the `pmap(9)` and `uvm(9)` interfaces take. NetBSD's UVM shares the names, and FreeBSD
  spells them `vm_paddr_t` and `vm_offset_t`. In all three they are integer typedefs, so C
  converts between them silently, and the review says what that has cost and what the BSDs do in
  its place.
- The address a device sees. NetBSD's `bus_dma(9)` is where the machine-independent DMA
  interface began, and OpenBSD and FreeBSD both carry a descendant of it. Its `bus_addr_t` is the
  address a driver hands a device, distinct in name from `paddr_t`, which is the split
  `VirtualDeviceAddress` makes. The review reads how `bus_dmamap_load(9)` produces it and where an
  IOMMU changes it.
- The cross-checks. Linux's `phys_addr_t` and `dma_addr_t`, and its `__iomem` and `__user`
  annotations, which the `sparse` checker enforces as separate address spaces, the nearest thing
  Linux has to a type for each kind. The `x86_64` crate's `PhysAddr` and `VirtAddr`, and the other
  Rust crates milestone 200's prior art lists (`memory_addr`, Redox's `rmm`, Theseus, Hubris). The
  `aarch64-paging` crate's `PhysicalAddress` and `VirtualAddress`, and Hafnium's struct-wrapped
  `paddr_t`, `vaddr_t` and `ipaddr_t`, which add a fourth kind, the intermediate physical address of
  a guest under a hypervisor. This list names these last two from memory, and the review reads them
  before it cites them.

From that reading the review answers four questions. Is `u64` on every target the right inner
word, or does a `usize` design, which most of the Rust crates choose, serve a stranger better? Do the
best designs share the omitted operators, conversions and `Default`, or regret them? Should
`VirtualDeviceAddress` keep that name for what `bus_dma(9)` and Linux both call a bus or DMA
address? And does a kind the crate lacks, such as the intermediate physical address, belong in it
now, later, or never?

## How the findings are recorded

The review's output replaces the brief above with the sibling form, as step 11a states it and
milestone 1111 shows it. Each finding carries a priority (P0 blocks any publish, P1 comes before the
first release, P2 may follow), the evidence at a named commit, the change, its door and its effort.
A `## Finding status` list holds one bullet per finding in `script/review-status`'s closed set of
states, and a lane that fixes a finding moves its bullet in the same pull request. The block turns
BUILT when every finding reads Done, At the move, At the release or Will not fix. Condition 1 of
[the first-publish appendix](0200-address-kinds-are-types/first-publish.md) then reads met.

Step 11a's three safeguards hold. A lane checks each finding against the code before it acts on
it. The review marks a claim it could not verify as unverified. A possible vulnerability goes to
the maintainer alone and stays out of the block.

## The one-way doors

A door is one-way when somebody outside the repository acts on it after the first release. These go
to calef, one at a time, each with background first and a recommendation, and nothing else does:

- Names. Any change to a public name, and the name of the aligning-down method, which milestone
  200 left provisional (built as `checked_previous_multiple_of`). The three type names and the
  crate's name stay closed unless a finding brings new evidence against one.
- Layout. The `repr(transparent)` wrapper over `u64` on every target. A consumer that transmutes,
  puts a type in a shared structure or crosses a foreign-function boundary acts on it the day it
  publishes.
- The trait surface. Which traits each type implements (`Copy`, `Eq`, `Ord`, `Hash`, the
  hexadecimal `Debug`, `kani::Arbitrary`), and which it refuses (`From`, `Into`, the operators,
  `Default`, `Display`, conversion between kinds). Adding one later is compatible and removing one is
  a break, so a finding that would add one is two-way and a finding that would remove one is not.
- Published behavior. That `new` checks nothing, canonical form included, and the overflow and
  zero-alignment answers of the checked methods.

Everything else is two-way, and the maintainer rules it provisionally and records it here.

## Open questions

- Whether the review also gives the crate's verdict for the combine review of milestone 1129 (the combine review: each crate's interface against the best in its space), which
  condition 3 of the appendix needs and which has no release review for this crate. The brief above
  already asks the best-in-class question 1129 asks. Recommended: no; this review stays the floor
  step 11a defines, and 1129 takes its findings as its baseline. Whether 1129 adds a release review
  for `memory_address_kinds` is the maintainer's to rule.

## Done when

- The review ran at a named commit of `partsfoundry/memory_address_kinds`, after milestone 200
  reads BUILT. Its findings replaced the brief in this block, in the sibling form.
- Every finding reads Done, At the move, At the release or Will not fix, and every one-way door
  above carries a ruling.
- Condition 1 of the first-publish appendix reads met.

## BUGS

- The prior-art list is a starting point, and it names some entries from memory. A reviewer who
  cites it without reading the source repeats whatever it gets wrong.
- The review cannot run before milestone 200, so condition 1 stays open at least as long as 200
  does, and 200's sequencing constraint on `kernel/src` sets that length.

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](0200-address-kinds-are-types/first-publish.md), which lives with
milestone 200, the block that builds the crate.

## Index row

`memory_address_kinds` is the one crate on journey 5 with no outside review milestone, so condition
1 of its first publish had no path to met. This block is the review's brief, run once milestone 200
builds the types into `moho_abi` and the driver crates. The review judges the three address types
against the best in their space, with OpenBSD's `paddr_t` and `vaddr_t` and NetBSD's `bus_dma(9)`
`bus_addr_t` as the models and Linux and the Rust address crates as cross-checks. Its findings then
become this block, and names, layout and the trait surface go to the architect.

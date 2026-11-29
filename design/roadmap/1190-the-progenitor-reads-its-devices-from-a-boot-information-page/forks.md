# Milestone 1190's forks

The design forks of [milestone 1190 (the progenitor reads its devices from a boot-information
page)](../1190-the-progenitor-reads-its-devices-from-a-boot-information-page.md), kept here under
[§212 (a prose budget)](../../decisions/0212-a-prose-budget-for-every-document.md). They are in
the order to ask them, since each later one builds on the ones before. Each answers the
seven questions of nifeos/nife:notes/skills/decisions/SKILL.md. Facts are from nifeos/nife's
`main` at `c88f244289` unless a line says otherwise. Every fork was ruled on 2026-11-29 (UTC), on
nifeos/record#157; the block's Rulings table states each ruling.

| fork | question | state |
|---|---|---|
| 1 | What an entry holds, and how absence reads | ruled A |
| 2 | Where the kernel puts the capabilities an entry names | ruled A |
| 3 | How kinds and interrupts are named | ruled A |
| 4 | How the page is versioned | the contract-crate precedent; residue ruled yes |
| 5 | How a multi-page window is described | settled by §330; its residue is fork 1's page count |

## Fork 1: what an entry holds, and how absence reads (ruled A)

Recommended: A. A fixed-size record per device or fact, a count of records in the header, and
absence written as no record.

- A. Each record holds a kind, an instance number (the second virtio disk is instance 1) and one
  kind-specific value word. It also holds up to three capability references by role (registers,
  interrupt, DMA run), each a slot and a page count, with an empty marker for a role it lacks. A
  fact is a record with no capability references: the seed instruction is kind `seed instruction`
  with the instruction in the value word. A device or fact the machine lacks has no record. The
  page has no "unknown" state, because the kernel is its only writer and checks every fact it
  writes.
- B. seL4's shape: variable-length chunks, each an id and a length, the reader skipping ids it
  does not know.
- C. One record per capability rather than per device: kind, role, slot.

1. *What else, and why it loses.* B buys variable length, which no entry here needs: the widest
   device today has three capabilities. It makes the reader a parser of lengths the page supplies,
   which is the bug class the sibling pages' fixed offsets avoid. C spreads a device over several
   records that the reader must regroup, and gives a fact no natural record.
2. *What the tree does.* Every kernel-to-process page uses fixed offsets and a magic
   (`environment_contract`, `base_digest_contract`, `current_cpu_contract`), and their readers are
   Kani-proved never to panic. Absence is an empty slot today (`NoSuchSlot`), so "no record" keeps
   its meaning.
3. *Prior art.* seL4 is B (read, `bootinfo_types.h`). Genode's devices ROM is per device, with
   each device's memory ranges and interrupts under it (release notes 20.05; element syntax
   recalled).
4. *Premise.* A record needs page counts because the progenitor cannot ask a capability for one:
   `PageFrame`'s methods are `MAP`, `REVOKE` and `SLICE` (`moho_abi` at `929c73a`). It sizes its
   mapping from the kind today, which is the per-device knowledge this milestone removes.
5. *Cost.* A at 32 bytes a record holds 128 records in a 4 KiB page; the table has 64 slots, so the
   page cannot run out first. B and C cost the same writer and a longer reader.
6. *Reversibility.* Two-way until a second writer exists: the kernel and the progenitor ship in
   one image and move together. One-way once another kernel serving the binary interface writes
   the page (§323 (the binary interface)).
7. *Same cost?* A would still win: fixed offsets are what the proofs already cover.

## Fork 2: where the kernel puts the capabilities an entry names (ruled A)

Recommended: A. The kernel keeps fixed slots for what is not a device and places device
capabilities first-free above them. The page is the only map from a device to its slots.

- A. As above. The page itself sits at a fixed slot, as the base digest page sits at 34.
- B. The kernel keeps today's fixed device slots and the page describes them.

1. *What else, and why it loses.* B leaves the progenitor able to hardcode a slot and gives every
   new device a slot number anyway, so it does not meet the milestone's purpose. It is a step on
   the way, not an end.
2. *What the tree does.* Every grant sits at an explicit slot with an `assert_eq!` on it
   (`kernel/src/user/progenitor_boot.rs`), by fork 2's 2026-10-07 ruling of milestone 811 (the
   boot services leave the kernel), which kept this page for later. The real-time clock's three
   slots (48 to 50) show the cost: the progenitor tells a kind by which slot holds a capability.
3. *Prior art.* seL4 places the untyped caps in a slot region and names the region in BootInfo
   (`untyped`, read); the root task finds caps through the page, not by number.
4. *Premise.* Milestone 166 (one boot loader) keeps the slot layout identical on every
   architecture. Under A the layout may differ from boot to boot, and parity moves to the page's
   format. That is the claim milestone 166 protects, restated, not dropped.
5. *Cost.* A removes every device field from `GRANTS` and every device `assert_eq!` from the
   kernel, and the progenitor's probes become a walk of the page. B changes neither.
6. *Reversibility.* Two-way: no program but the progenitor sees the slots, and both ship together.
7. *Same cost?* Yes; A is also the cheaper long-run shape, as each new device stops costing a slot.

## Fork 3: how kinds and interrupts are named (ruled A)

Recommended: A. A kind is a number in the contract crate, never reused and never renumbered,
as an interface number is. The slot of its `Interrupt` capability names an interrupt; the
page carries no hardware interrupt number.

- A. As above. A reader skips a record whose kind it does not know, so adding a kind is not a
  layout break.
- B. A kind is a device-tree `compatible` string, as Linux and Genode's `compatible` property
  match drivers.
- C. The page carries each interrupt's hardware number beside the capability.

1. *What else, and why it loses.* B puts strings the page supplies into the progenitor's match,
   which §111 (inert configuration is a validated page)'s closed-domain rule exists to refuse, and
   `x86_64` has no device tree to take them from. C hands the progenitor a number it cannot use:
   the kernel mints each `Interrupt` capability around its number
   (`interrupt_capability_rights` in `kernel/src/capability_object.rs`), and the holder only waits
   on it and acknowledges it (`moho_abi`'s `interrupt::WAIT`, `ACKNOWLEDGE`).
2. *What the tree does.* Interface numbers are each interface's for good, and a format change is a
   new version, never a new number (`base_digest_contract::INTERFACE_ID`'s doc).
3. *Prior art.* seL4's chunk ids share one global list (`bootinfo_types.h`, read). In Genode a
   client names a device and never its interrupt (release notes 20.05). seL4 puts no interrupt in
   BootInfo, because its root task holds `IRQControl`; the progenitor does not, so C has no seL4
   precedent here.
4. *Premise.* Nothing in userspace reads an interrupt number today; checked by the absence of any
   number in the `Interrupt` methods above.
5. *Cost.* Equal for A and B in the writer; B adds string matching to the reader.
6. *Reversibility.* A kind number is one-way once a second writer or reader exists; until then the
   two programs move together.
7. *Same cost?* Yes.

## Fork 4: how the page is versioned (the precedent; residue ruled yes)

Recommended, and the tree's precedent: a contract crate, `crates/<name>_contract`, with an
8-byte ASCII magic whose last character is the layout version, `VERSION`, and an `INTERFACE_ID`
that the progenitor declares in its `INTERFACES` note. A layout break bumps the version and
re-mints the magic; a new kind is an addition, not a break, by fork 3.

1. *What else.* seL4 has no version field and grows by new chunk ids (read). Binding the page to
   `moho_abi::VERSION` alone would make every page change a binary-interface change.
2. *What the tree does.* `base_digest_contract` is this exact case, a page the kernel writes once
   for the progenitor alone, with names ratified on nifeos/nife#3102 (2026-11-03 UTC).
3. to 6. As fork 1: two-way until a second writer.
7. *Same cost?* Yes.

The residue: whether this page is part of the binary interface under §323. It would be if
another kernel serving that binary interface had to write it. Ruled yes on 2026-11-29 (UTC): the
crate says so, because a progenitor built for the binary interface reads it on any such kernel.

## Fork 5: how a multi-page window is described (settled by §330)

§330 (a `DeviceFrame` names a run of pages) settles it: an xHCI register window is one
`DeviceFrame` of about a dozen pages, so it is one capability reference in its record, not a
dozen. The residue is the page count, which the record carries because no method reads it back
(fork 1, question 4).

---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: the-board-image-takes-the-owners-opt-in-for-one-run
milestone_dependencies: none
decision_dependencies: 23, 86
machine_requirements: riscv64 silicon with a DesignWare Mobile Storage Host controller and a removable card
specific_machine: radon (the storage bench runs there)
needs_person: yes
---
# 1316. The board image takes the owner's opt-in for one run

Raised 2026-12-09 (UTC) by lane `lane/dma-drivers-refused-without-iommu` (nifeos/nife#4626), which gates the SD/MMC host server and virtio-mmio behind the owner's word as §86 (whether an NVMe driver can leave the kernel) A and §23 (multi-queue DMA confinement) rule.

Reuse: `refuse_the_owners_word` and `board_loader_digests` in nife's `xtask/src/board.rs` already parse and check the words a card carries. No outside crate applies, since the word and the card script are nife's own.

Name: provisional. The lane mints no name.

## The gap

After nifeos/nife#4626, the kernel refuses the storage bench's step through the EL0 block server on the VisionFive 2 unless the kernel's command line carries `nife.unconfined=designware_mobile_storage`. The bench proof in the kernel is already there; the owner's word is what is missing.

No script writes that word. The card writer refuses it on purpose: `refuse_the_owners_word` stops a card from carrying any `nife.unconfined=` word, because §86 makes it the owner's word alone. So today the owner who runs the bench has to stop at U-Boot and type the word into `bootargs` by hand on every boot. A bench run that nobody watches cannot reach the EL0 step at all, and the bench says so in one line rather than failing.

## The work

1. Ask the architect whether a flag the owner types on one `script/board-image` run counts as the owner's word under §86. The flag would name the drivers, for example `--owner-opts-in designware_mobile_storage`. This is a one-way question about who may write the word, so this proposal picks no answer.
2. If it counts, add the flag. The script writes the word into that one card's boot script and prints a line saying so. The default stays unchanged: with no flag, the card refuses the word as it does now.
3. Add a test that a card made without the flag still refuses the word, and one that a card made with it carries exactly the drivers named.

## Index row

nifeos/nife#4626 refuses the SD/MMC host server without the owner's word, and the card writer refuses to write that word, so the storage bench reaches its EL0 step only when the owner types the word at U-Boot. This asks whether a one-run flag on `script/board-image` may carry it, and adds the flag if so.

---
status: NOT-STARTED
raised: 2026-12-01
promoted_from: designware-mobile-storage-card-detect-interrupt
milestone_dependencies: 1195
decision_dependencies: none
machine_requirements: riscv64 silicon with a DesignWare Mobile Storage Host controller and a removable card
specific_machine: radon (its card slot is the one this was raised on)
needs_person: yes
---
# 1299. The `designware_mobile_storage` driver learns of a card change from its interrupt

Raised by `milestone/1149-designware-mobile-storage-waits-on-interrupts` while writing
milestone 1195 (`designware_mobile_storage` waits on its interrupt between polls).
That milestone leaves the card-detect bit masked: `HostController::is_card_present` reads the
card-detect register only when a caller asks.

Reuse: the wait hook and the `Interrupt` grant that milestone 1195 builds.

A caller that holds the line could learn of an inserted or removed card without asking, if the
crate unmasks the card-detect bit and reports it. Whether any caller wants that is open: radon's
card is fixed in its slot, and the block server reads the card at start.

## Index row

The SD/MMC driver learns of a card change from its interrupt, so a caller need not poll the card-detect register.

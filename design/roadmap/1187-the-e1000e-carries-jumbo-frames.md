---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: 1057, 1129
decision_dependencies: none
machine_requirements: an x86_64 PC with an I219 and a wired peer that takes 9000-byte frames
specific_machine: xenon (the I219 workaround runs only on silicon)
needs_person: yes
---
# 1187. The `e1000e` driver carries jumbo frames

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1185-1190-e1000e-feature-milestones`.)*

Raised 2026-11-29 (UTC). `MAXIMUM_FRAME_BYTES` is 1518 (one VLAN tag) and `BUFFER_BYTES` is 2048
in `partsfoundry/e1000e_ethernet` at `db87eec`. The ring and buffer layout in `src/layout.rs` and the Kani
proofs in `src/proofs.rs`, `src/receive_proofs.rs` and `src/ring_proofs.rs` rest on both.

Why a stranger would want it: a storage or cluster network set to a 9000-byte MTU, where a host
that takes only 1518 cannot join.

Reuse: the layout functions, which already compute every offset from the constants. A search of
the roadmap for `jumbo`, `MTU` and `MAXIMUM_FRAME_BYTES` found 1057's P2-1 (the VLAN frame, done)
and P2-6 (the ring size), and no jumbo milestone.

## Prior art

- OpenBSD (`openbsd/src@67bfa48`), `sys/dev/pci/if_em.c`: `em_attach` sets a maximum frame of 9234
  bytes for the 82574 and for pch2 through `em_pch_ptp`, Sunrise Point included, and 4096 for the
  first PCH. It keeps 2048-byte receive buffers, sets RCTL.LPE whenever the maximum frame passes
  1518, and `em_rxeof` chains the buffers of one frame until the descriptor marked EOP. It carries
  no jumbo workaround for the I219's PHY.
- Whether the I219 needs CTRL_EXT.LSECCK set for jumbo frames is unsettled: neither BSD driver
  tests it, and the bench run settles it.
- FreeBSD (`freebsd/freebsd-src` main at `f5f924ebd309`), `sys/dev/e1000/if_em.c`: `em_if_mtu_set`
  allows 9234 for the 82574 and for pch2 through the newest PCH. On pch2 and later,
  `em_initialize_receive_unit` calls `e1000_lv_jumbo_workaround_ich8lan` from `e1000_ich8lan.c` when
  the MTU passes 1500, and that workaround forces CRC stripping (RCTL.SECRC), which FreeBSD sets for
  every part already. It sets RCTL's buffer size to 4096, 8192 or 16384 bytes to match larger
  buffers, and the receive path still chains descriptors until EOP. FreeBSD carries the I219
  workaround OpenBSD lacks, so the crate ports from both.

## The interface it changes

The constants are public, and a caller sizes its region from
`DIRECT_MEMORY_ACCESS_REGION_BYTES`. 1057's P2-6 ruled the ring size fixed for 0.1, and one-way
when it changes. The buffer size stays at 2048 bytes for 0.1 too, and the release words the
constants and the layout functions for standard frames (ruled 2026-12-24 UTC,
partsfoundry/e1000e_ethernet#108). That wording leaves the options below open as later additions,
except option C.

- Option A, recommended: a defaulted const parameter, `DataPlane<const BUFFER_BYTES: usize = 2048>`,
  with the layout as functions of it. Today's callers compile unchanged, because `DataPlane::new`
  stays for the default size, and Kani proves each size the crate offers.
- Option B: a second type for jumbo frames beside `DataPlane`, an addition with a second copy of the
  proofs.
- Option C: the size as a value given to `DataPlane::new`, which turns public constants into
  methods and breaks every caller.

## Dependencies

- A choice among the options above, together with 1057's P2-6 and milestone 1129 (the combine
  review)'s DMA-region decision.
- `net_stack`'s MTU, which today assumes 1500.

Effort: M for the crate and proofs, S for the workaround port, and a bench run.

## Done when

On xenon, with the workaround applied, a 9000-byte frame each way between the I219 and a wired peer
arrives whole, and the crate drops and counts a frame one byte over the maximum it sets. 1518-byte
traffic runs at the rate it does today. Under QEMU's e1000e the 82574L path passes the same checks.

## Index row

The `e1000e` driver stops at a 1518-byte frame, and its layout and proofs rest on that bound.
Jumbo frames need a buffer size that a caller can choose, added beside the standard one, then a
port of FreeBSD's jumbo workaround for the I219 and a bench run on xenon.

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
in `partsfoundry/e1000e` at `db87eec`. The ring and buffer layout in `src/layout.rs` and the Kani
proofs in `src/proofs.rs`, `src/receive_proofs.rs` and `src/ring_proofs.rs` rest on both.

Why a stranger would want it: a storage or cluster network set to a 9000-byte MTU, where a host
that takes only 1518 cannot join.

Reuse: the layout functions, which already compute every offset from the constants. A search of
the roadmap for `jumbo`, `MTU` and `MAXIMUM_FRAME_BYTES` found 1057's P2-1 (the VLAN frame, done)
and P2-6 (the ring size), and no jumbo milestone.

## Prior art

- Linux (`torvalds/linux` v7.0, `028ef9c96e96`), `drivers/net/ethernet/intel/e1000e/ich8lan.c`:
  `max_hw_frame_size` is 9022 for every PCH from pch2 on, Sunrise Point included, and 4096 for the
  first PCH. Jumbo frames on pch2 and later need CRC stripping (`e1000_change_mtu`), need
  `e1000_lv_jumbo_workaround_ich8lan` (PHY and MAC settings), and Linux refuses them when
  CTRL_EXT.LSECCK is clear. The 82574 takes 9234 (`DEFAULT_JUMBO`). Receive sets RCTL.LPE and uses larger buffers.
- FreeBSD (`freebsd/freebsd-src` main at `7dac8828428d`), `sys/dev/e1000/if_em.c`:
  `em_if_mtu_set` allows 9234 for the 82574 and for pch2 through the newest PCH, and calls
  `e1000_lv_jumbo_workaround_ich8lan` from `e1000_ich8lan.c` when the MTU passes 1500. This is the
  source to port from.

## The interface it changes

The constants are public, and a caller sizes its region from
`DIRECT_MEMORY_ACCESS_REGION_BYTES`. 1057's P2-6 ruled the ring size fixed for 0.1, and one-way
when it changes. The buffer size is the same kind of door, and it is one-way before 0.1.0: it
needs the architect.

- Option A, recommended: a defaulted const parameter, `DataPlane<const BUFFER_BYTES: usize = 2048>`,
  with the layout as functions of it. Today's callers compile unchanged, and Kani proves each size
  the crate offers. A later release can add a default after 0.1.0, but only if the layout constants are
  already worded as the default instance's.
- Option B: a second type for jumbo frames beside `DataPlane`, an addition with a second copy of the
  proofs.
- Option C: the size as a value given to `DataPlane::new`, which turns public constants into
  methods and breaks every caller.

## Dependencies

- The ruling above, decided with 1057's P2-6 and milestone 1129 (the combine review)'s DMA-region decision.
- `net_stack`'s MTU, which today assumes 1500.

Effort: M for the crate and proofs, S for the workaround port, and a bench run.

## Done when

On xenon, with the workaround applied, a 9000-byte frame each way between the I219 and a wired
peer arrives whole, and the crate drops and counts a 9019-byte frame. 1518-byte traffic runs at
the rate it does today. Under QEMU's e1000e the 82574L path passes the same checks.

## Index row

The `e1000e` driver stops at a 1518-byte frame, and its layout and proofs rest on that bound.
Jumbo frames need a ruling on how the buffer size enters the public interface before 0.1.0, then a
port of FreeBSD's jumbo workaround for the I219 and a bench run on xenon.

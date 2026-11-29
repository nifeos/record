---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: 1182
decision_dependencies: none
machine_requirements: a PC with an I219 of each generation claimed (Comet Lake, Cannon Lake, Tiger Lake, Alder Lake, Meteor Lake and later)
specific_machine: none (the project has only xenon's Sunrise Point I219)
needs_person: yes
---
# 1189. The `e1000e` driver claims the PCH generations after Sunrise Point

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1185-1190-e1000e-feature-milestones`.)*

Raised 2026-11-29 (UTC). `partsfoundry/e1000e` at `db87eec` claims the 82574L and the Sunrise Point
I219 ids, and a doctest asserts that `0x0d53` is not claimed. Milestone 1182 (a second I219 configuration runs on silicon) says that a later
generation needs workarounds the crate does not carry, as a milestone of its own; this is it.

Why a stranger would want it: almost every Intel desktop and laptop sold since 2018 has a later
I219, and the crate refuses all of them.

Reuse: the ported Sunrise Point sequences in `src/platform_controller_hub/`. A search of the
roadmap for `Cannon Lake`, `Comet Lake`, `Tiger Lake`, `0x0d53` and `pch_cnp` found only 1182.

## Prior art, and what each generation needs

Read from Linux (`torvalds/linux` v7.0, `028ef9c96e96`), `drivers/net/ethernet/intel/e1000e`
(`hw.h`, `netdev.c`, `ich8lan.c`), and FreeBSD (`freebsd/freebsd-src` main at `7dac8828428d`),
`sys/dev/e1000` (`e1000_api.c`, `e1000_ich8lan.c`, `if_em.c`). Linux lists 44 I219 ids after
Sunrise Point.

- Comet Lake `0x0d53` and `0x0d55` (I219-LM12 and V12): both drivers class them as Sunrise Point
  (Linux `board_pch_spt`, FreeBSD `e1000_pch_spt`). They need two table rows and a bench run, no new
  workaround. The other Comet Lake ids, `0x0d4c` to `0x0d4f`, are Cannon Lake class.
- Cannon Lake and Comet Lake (`pch_cnp`): the same flash and NVM paths as Sunrise Point. Linux adds
  S0ix power flows, which FreeBSD lacks.
- Tiger Lake (`pch_tgp`): both drivers stop writing the NVM checksum-valid fix. Linux sets
  `E1000_FFLT_DBG_DONT_GATE_WAKE_DMA_CLK` for a packet-loss issue; FreeBSD does not.
- Alder Lake (`pch_adp`): Linux sends the management engine's dynamic power gating requests
  through H2ME; FreeBSD does not.
- Meteor Lake and later (`pch_mtp`, `lnp`, `ptp`, `nvp`): both reconfigure K1 through FEXTNVM12
  (`e1000_reconfigure_k1_params`) and set a PLL clock gate value of `0x1D5` at 1000 Mbit/s. Linux
  turns K1 off and retries the PHY twice. From `pch_ptp` on, both clear CTRL_EXT.DPG_EN after reset.

FreeBSD is the source to port from. Where only Linux carries a workaround, the crate cannot copy
it, and the block for that generation names the gap.

## The interface it changes

Table rows are additions, and `is_supported_device` and `model_name` keep their shape, so the door
is two-way. One promise changes: `is_platform_controller_hub_device` documents every claimed I219 as
Sunrise Point class. Recommended: the generation stays private, and the predicate keeps meaning
"an I219", as 1145's D2 keeps the device table inside the crate.

## Dependencies

- A bench run per generation: no simulator shows a workaround working, and 1182's part 2 waits for
  the same thing, a second I219 part.

Effort: S for the two Comet Lake rows; M for each later generation.

## Done when

For each generation claimed, a bench log under nife's `bench/` shows bring-up, link at 1000 Mbit/s
and the network bench, and the ids enter the table with it. The Comet Lake rows come first. A
generation with no board stays refused, and README's BUGS names it.

## Index row

The `e1000e` driver refuses every I219 after Sunrise Point. Two Comet Lake ids are Sunrise Point
class in both reference drivers and need only rows and a run; Cannon Lake through Meteor Lake and
later each need ported workarounds and a board.

---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: 1181, 804
decision_dependencies: none
machine_requirements: an x86_64 PC with an I219, a wired peer, and a person to pull and replace the cable
specific_machine: xenon (only a real cable raises the link-change cause)
needs_person: yes
---
# 1188. The `e1000e` driver wakes on transmit completion and on a link change

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1185-1190-e1000e-feature-milestones`.)*

Raised 2026-11-29 (UTC). In `partsfoundry/e1000e` at `db87eec` only receive can wait on an
interrupt (`enable_receive_interrupts`, `acknowledge_interrupt`). Transmit completion and the
link-status change stay polled, with their causes masked.

Why a stranger would want it: a sender with a full transmit ring sleeps until a descriptor frees
instead of polling `can_transmit`, and the driver sees a pulled cable when it happens instead of at the
next poll.

Reuse: the interrupt cause and mask registers in `src/registers.rs`, and `acknowledge_interrupt`,
which already returns the cause bits. A search of the roadmap for `link status`, `TXDW` and `LSC`
found milestone 1181 (receive by interrupt), which leaves the link cause masked. It also found
804, which runs the PHY's link-up check once at boot and names the link-change cause as its option 2. Neither tracks either cause as work.

## Prior art

- Linux (`torvalds/linux` v7.0, `028ef9c96e96`), `drivers/net/ethernet/intel/e1000e`:
  `IMS_ENABLE_MASK` (`defines.h`) takes TXDW and LSC with the receive causes. `e1000_intr_msi`
  (`netdev.c`) reads ICR once; on LSC it marks the link for checking and runs the watchdog, and on
  ECCER for `e1000_pch_lpt` and later it resets the device. The NAPI poll reaps transmit
  completion.
- FreeBSD (`freebsd/freebsd-src` main at `7dac8828428d`), `sys/dev/e1000/if_em.c`: `em_msix_link`
  handles LSC and RXSEQ through `em_handle_link`; iflib reaps transmit completion. FreeBSD has no
  ECCER handling.

## The interface it changes

New cause constants and enable functions for transmit and for link beside the receive ones: an
addition, so the door is two-way. `RECEIVE_INTERRUPT_CAUSES` keeps its meaning.

## Dependencies

- Milestone 1181 (receive by interrupt), which this milestone extends to the other two causes
  without repeating it. 1181 holds a fork on who reads ICR, which sits on BAR0 page 0. Every
  cause shares ICR, so this milestone takes whichever option 1181 rules.
- Milestone 804 (the I219 reconfigures its PHY when link comes up): the kernel runs `link::check_for_copper_link` once in its boot link wait, and
  this milestone runs it on each link change, 804's option 2.
- ECCER: this milestone leaves it masked and adds it to BUGS, since only Linux handles it.

Effort: S for the crate, M for `net_stack`'s transmit wait and link handling.

## Done when

On xenon, a sender that fills the transmit ring sleeps and resumes on TXDW, with the bench's send
rate no lower than today's. A person pulls the cable and plugs it back, and the console shows the
link down and up from the interrupt, with no poll between.

## Index row

Only receive wakes the `e1000e` driver; it polls for transmit completion and link changes. Two more
causes on the same interrupt let a full ring sleep and the driver see a pulled cable at once, after 1181
rules who reads the cause register.

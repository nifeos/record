---
status: PARTIAL
raised: 2026-10-20
milestone_dependencies: 53
decision_dependencies: none
machine_requirements: riscv64 silicon with two DesignWare Ethernet QoS ports; a cable a person moves between them
specific_machine: radon (the only machine nife runs on with a second JH7110 port, and the one whose second jack found nothing on 2026-10-20)
needs_person: yes
---
# 940. radon's second Ethernet port: the driver brings up `ethernet@16040000` as well

*(Number, title and slug provisional.)*

calef asked for this on 2026-10-20 (UTC), at the bench: "Lets create a milestones to get jack `#1`
also working." A writing-only lane wrote it the same day and built nothing.

## Why

radon, a VisionFive 2 v1.3B, has two RJ45 jacks. Each is a Synopsys DesignWare Ethernet QoS
controller behind its own Motorcomm YT8531: `gmac0` at `0x1603_0000` and `gmac1` at
`0x1604_0000`. Milestone 53 (the board's own peripherals: network and storage on real silicon)
drives only the first. Its first bench runs, on 2026-10-20 (UTC), on branch
`milestone/53-radon-first-runs` (`bench/radon-2026-10-20/network-bench-{1,2,3}.log`):

- U-Boot 2021.10 links on either jack.
- With the cable in `gmac0`'s jack, `network_bench` reached a 1000 Mbit/s link, a DHCP lease and
  `coherence : Coherent`. The PHY read `id 0x4f51e91b`, 1800 mV I/O, settings from `Fallback`.
- With the cable in `gmac1`'s jack, nife printed `link : NONE after 5003 ms`. That is expected
  and not a fault: nothing in the tree touches `0x1604_0000`.

So a person who plugs radon in by the jack nearest to hand has a one-in-two chance of no network,
and nothing on the console says to try the other one. The firmware has no such limit.

## What the tree has

`gmac0` is the only port the code names, and the sources this tree read already show the shape of
a second port.

- The port. `machine_discovery::jh7110::designware_ethernet::discover` returns the first node
  matching either compatible, which is `gmac0` in both trees. `GMAC1_REGISTERS_PHYSICAL_ADDRESS`
  exists in `crates/machine_discovery/src/jh7110/designware_ethernet.rs` and nothing reads it. `DeviceTreeBlob`'s lookups
  answer the first match; the node name, `ethernet@16040000`, is the same in both trees, so
  `node_register_regions` and `node_prop` by name reach the second.
- The clocks and resets. `crates/jh7110_clock_and_reset` has `GMAC0_SYSTEM_BRING_UP` and
  `GMAC0_ALWAYS_ON_BRING_UP`, split across two domains. `gmac1` lives wholly in SYS. Mainline's
  `jh7110.dtsi` (torvalds/linux `f47d223627f8`, read 2026-10-20) names its clocks `GMAC1_AXI` (98),
  `GMAC1_AHB` (97), `GMAC1_PTP` (102), `GMAC1_TX_INV` (106) and `GMAC1_GTXC` (107), and its resets
  `SYSRST_GMAC1_AXI` (66) and `SYSRST_GMAC1_AHB` (67). The v1.3B board file sets `GMAC1_TX` (105)'s
  parent to `GMAC1_RMII_RTX` (101) beside `starfive,tx-use-rgmii-clk`, the same arrangement
  `gmac0` has in AON. The `SYS` domain's arithmetic already covers reset 66 and clock 107.
- The interface select. `GMAC0_SYSCON_OFFSET` and `select_rgmii` write bits 18 to 20 of the
  AON syscon's word `0xc`. `gmac1`'s is in the other syscon: mainline's `starfive,syscon =
  <&sys_syscon 0x90 0x2>`, bits 2 to 4 of word `0x90` at `0x1303_0000`. That window is
  `SYS_SYSCON_BASE` in the clock crate, mapped by step 6c-prime of `kernel/src/arch/riscv64/mmu.rs`
  only when the PMIC plan exists. The vendor U-Boot's board code for `gmac1`'s select was not read.
- The PHY settings. `vendor_phy` looks up the tree's first `ethernet-phy@0`, and the fallback
  is `Settings::FALLBACK_GMAC0`. `gmac1`'s values differ, and both trees agree on them
  (`crates/designware_ethernet/tests/fixtures/jh7110-gmac-{vendor,mainline}.dts`): receive delay
  `0x2` (300 ps), transmit delay 0, transmit clock not inverted at 1000 Mbit/s. `gmac0`'s are
  `0xa`, `0xa` and inverted. On silicon `gmac0` read `Fallback`, so radon's own tree did not yield
  the vendor spelling; a `gmac1` brought up the same way today would get `gmac0`'s delays. The two
  trees also disagree on inverting at 10 Mbit/s, for both ports.
- The PHY address. Mainline's `phy1` is `ethernet-phy@1` with `reg = <0>`, on `gmac1`'s own
  MDIO bus. The vendor node has no `reg`, and `vendor_phy` reads a missing `reg` as 0, which agrees.
  `Discovered::phy_address`'s doc comment says a unit address is the second choice; the code does
  not do that, and for `gmac1` it would be wrong.
- One port, one process. `kernel/src/designware_ethernet.rs` keeps one `REGION` and one
  `LAST_REPORT`. `crates/designware_ethernet/src/process.rs` puts the DMA region at the address
  virtio and `e1000e` use, because "a `net_stack` drives one NIC, never two". The progenitor holds
  one kernel-built `Stack` in slots 29 and 30 (`grant_kernel_network_stack` in
  `kernel/src/user/progenitor_boot.rs`), filled by the first of `e1000e` and this driver.
- The bench. `kernel/src/network_bench.rs` prints one port's account and says `gmac0
  interface` in its syscon line.

## Which port the boot uses: the first to lease

Ruled by calef on 2026-10-20 (UTC), on #2470: "Lets do a and create a milestones for b." The boot
hands `net_stack` the port that gets a DHCP lease first, and `gmac0` when both would. A lease, not
a link: a jack cabled to a switch with no DHCP server behind it links and must not win.

- Ports are tried in order, `gmac0` then `gmac1`, skipping one with no link after the existing
  5 s. One `net_stack` and one DMA region serve at a time, so trying in order is what keeps this
  inside one data plane, and it gives `gmac0` the tie.
- A port that links and gets no lease within a bound loses: the boot ends its `net_stack`, stops
  its controller and tries the next port. No such bound exists today. `net_stack` retries
  DISCOVER for ever and the kernel blocks on its report (`kernel/src/network_bench.rs`'s BUGS), and
  `designware_ethernet_service` refuses a second wiring while the first server lives. Both change
  here. The bound's value is the lane's to choose and to state.
- The cost is boot time when `gmac0` links to a network with no DHCP server: one bound's worth.
  The console names the port chosen and why each other port lost (no link, or no lease).

Both ports at once, each its own `Stack`, is the milestone #2471 adds (a machine on two networks
at once). It waits on a socket-contract decision and builds on this block's per-port table. A port
named by configuration was refused: a person would have to know which jack the cable is in, which
is the failure on 2026-10-20.

Reuse: OpenBSD's `if_dwqe_fdt.c` (`dwqe_setup_jh7110`), already adapted for `gmac0`, picks the
port by the controller's address, so its `gmac1` path is the one to adapt (its handling of the
second port's syscon is to be read, not assumed). Linux's `dwmac-starfive.c` and mainline's device tree (GPL) are
read for facts only, as milestone 53 does. No existing code in this tree chooses between two NICs;
the policy is a loop over the ports in order.

## State

Landed in nifeos/nife (draft pull request #4676 until it merges):

- Criterion 1, as `machine_discovery::jh7110::designware_ethernet::PORTS`: each port's registers,
  the syscon and word holding its interface select, and its PHY fallback. The crate
  `designware_ethernet_quality_of_service` knows no chip, so the data sits beside the discovery.
- Criterion 2: discovery finds `gmac1` in both fixtures; its PHY settings read from its own node.
- Criterion 3, in nife's `crates/jh7110_clock_and_reset_devices` as `SECOND_ETHERNET_PORT_BRING_UP`
  and not in the partsfoundry clock crate (nife may not pin an unmerged branch).
- Criterion 4: the kernel records and maps both ports, the control process takes its port in its
  spawn words, and the SYS syscon page is mapped when `gmac1` is described.
- Criterion 5, in part: the boot tries `gmac0` then `gmac1` and takes the first with a link. The
  booted system tries `gmac1` only once `SECOND_PORT_PROVEN_ON_SILICON` is set.
- Criterion 6: one block of bench lines per port tried, the `syscon` line naming its port.

What remains:

- Criterion 5's bound: a port that links and gets no lease stays, since `net_stack`
  retries DISCOVER for ever. The bound, the ending of that `net_stack` and the stopping of its
  controller are a lane of their own.
- Criterion 7: a bench session with a person moving the cable.
- Criterion 8: `notes/designware-ethernet.md` here still says `gmac0` only.
- Moving `SECOND_ETHERNET_PORT_BRING_UP` into the partsfoundry clock crate beside
  `GMAC0_BRING_UP`, then a nife pin bump.

## Follow-on

- **Outstanding.** Criterion 5's bound on the DHCP wait, with the ending of that port's `net_stack`
  and the stopping of its controller. `net_stack` still retries DISCOVER for ever, as the second-port work on
  nifeos/nife's draft pull request #4676 leaves it.
- **Outstanding.** Criterion 7, the bench session with a person moving the cable. No `bench/radon-*` log on
  nifeos/nife's main shows nife linking or leasing on `gmac1`; the logs from 2026-10-20 on show
  `gmac0` only, and the firmware's own lines name `ethernet@16040000` as `eth1`.
- **Outstanding.** Criterion 8, `notes/designware-ethernet.md`, which still says `gmac0` only.
- **Outstanding.** Moving `SECOND_ETHERNET_PORT_BRING_UP` into the partsfoundry clock crate beside
  `GMAC0_BRING_UP`, then a nife pin bump.
- **Recorded.** The receive rate, the cable moved after boot, `gmac1`'s unread vendor select, the
  `ALWAYS_ON_SYSTEM_CONTROLLER_*` names and the `Fallback` source, each in this block's BUGS in
  `design/roadmap/0940-second-jh7110-ethernet-port.md`.

## Exit criteria

1. `crates/designware_ethernet` describes each port as data: its base, its clock and reset plans,
   its syscon window, offset and shift, and its PHY fallback. `gmac0`'s entry is today's constants.
   `gmac1`'s cites mainline at `f47d223627f8` and the fixtures above. No function in the crate
   names `gmac0` in its body.
2. Host tests run against the existing vendor and mainline fixtures. Discovery finds both ports in
   each tree. `gmac1`'s PHY settings read receive `0x2`, transmit 0 and no inversion at 1000 Mbit/s
   from either spelling, and the vendor lookup reads the port's own child node. `gmac1`'s
   interface select changes bits 2 to 4 of its word and nothing else.
3. `crates/jh7110_clock_and_reset` carries `gmac1`'s plan, and a host test shows its reset steps
   land on reset numbers 66 and 67 of the SYS domain and its parent select on clock 105.
4. The kernel maps and brings up both ports' control planes when the tree names both, with a
   report per port. The SYS syscon window is mapped whenever a JH7110 Ethernet port is described,
   not only when the PMIC plan exists.
5. The boot tries the ports in order and keeps the first to lease, under a stated bound on the DHCP
   wait. A port that links without leasing has its `net_stack` ended and its controller stopped
   before the next is tried. The console names the port chosen and, for each other port, whether
   it had no link or no lease.
6. `network_bench` prints one block of lines per port (`nic`, `syscon`, `phy`, `link`), the
   syscon line naming the port it read, and runs the coherence probe on the port it hands out.
7. **On radon, with a person moving the cable.** With the cable in `gmac1`'s jack, the bench
   prints a `link` line, a `dhcp : leased` line for `0x16040000` and `verdict
   LEASED-AND-MEASURED`, as `gmac0` does. With the cable in `gmac0`'s jack, the run matches 53's. With `gmac0` cabled to a switch that serves no DHCP and `gmac1` to the local area
   network, the boot gives `gmac0` up after the bound and leases on `gmac1`. Both logs are committed
   under `bench/radon-<date>/`, each recording its port's PHY id, I/O voltage and settings source.
8. `notes/designware-ethernet.md` says the cable may go in either jack, its runbook covers both,
   and its BUGS loses "`gmac0` only".

## BUGS

- **The receive rate on radon is milestone 53's**, measured on `gmac0` at 14.3 Mbit/s on a gigabit
  link. The transfer completes, so criterion 7 asks for a measured one; this milestone does not
  raise the rate.
- **A cable moved after boot is not followed.** The boot chooses the port once. Re-choosing on
  link loss needs the interrupt-driven link state that 53's polled driver does not have.
- **`gmac1`'s interface select in the vendor U-Boot is unread.** The offset and shift come from
  mainline alone; the bench's syscon line before and after is the check.
- **`ALWAYS_ON_SYSTEM_CONTROLLER_*` names one syscon of two.** With `gmac1`'s select in the SYS
  syscon, the constants for the always-on one (kind, virtual address) read as the only
  system controller. A rename that names the domain (a proposal, since names are the architect's)
  belongs in its own lane after the bench run, so it does not move code the bench is proving.
- **Why `gmac0` read `Fallback` on silicon is unexplained.** It matters more here, since a wrong
  fallback for `gmac1` is a link that resolves and frames that do not move. Criterion 7 records the
  source per port. Finding why radon's tree lacks the vendor properties is 53's.

## Index row

radon has two Ethernet jacks and nife drives only `gmac0`'s, so a cable in the other one, `gmac1`
at `0x1604_0000`, gets no network although the firmware links on it. Describe each port as data,
give `gmac1` its SYS-domain clocks, SYS-syscon interface select and its own PHY delays, and have
the boot hand `net_stack` the first port to get a DHCP lease, `gmac0` first.

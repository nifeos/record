---
status: PROPOSED
raised: 2026-12-23
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# The xHCI withheld range is checked against its BAR

Raised 2026-12-23 (UTC) by lane `lane/744-audit-cadence`, from finding 8 of
[the 2026-12-23 security audit](../../audit-reports/2026-12-23-radons-pcie-root-port.md). Name:
provisional.

Reuse: `pci_configuration_space::msix_capability` and `register_window`, both already in use; no new crate.

## Why

`pci::find_xhci_device` withholds the MSI-X table and pending-bit array from the driver's register
window using byte ranges that `pci_configuration_space::msix_capability` reads from the device's
own configuration space. It checks the table bar's index and never checks that a range fits BAR0.
A device that names an offset past the BAR leaves `withheld` overlapping no mapped page, and
`driver_process_contract::extensible_host_controller_interface::register_window` masks no page
out. A driver could then write the table the kernel meant to keep from it.

On a machine that routes the controller's interrupt by INTx (a PLIC, as on radon and the riscv64
runner's default, or a GIC with no ITS), `function_interrupt` returns the INTx line without calling
`program_msix`. `program_msix` checks entry 0 against the BAR and refuses the function, so the
gap stays latent where an MSI vector exists and the machine can route one.

Severity low: only a device that misreports its own table opens the gap.

## What changes

- In `kernel/src/pci.rs`'s `find_xhci_device`, refuse the function, or withhold the whole register
  file, when the table or pending-bit range the capability names does not lie inside
  `bar_size_bytes`. Pass no unchecked range to `register_window`.
- Add a host test for a capability whose offset lies past the BAR and one whose size runs past
  the BAR.

## Done when

- `find_xhci_device` refuses or withholds the whole BAR for both malformed capabilities.
- The kernel host tests pass.

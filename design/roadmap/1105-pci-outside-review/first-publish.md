---
crate: pci_configuration_space
repository: partsfoundry/pci_configuration_space
review: met
names: met
combine: met
soak: met
next: None. The crate is on crates.io
---
# First publish

An appendix to [the milestone](../1105-pci-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1105-pci-outside-review.md) reads BUILT. Its last item, `intx_interrupt_number`, went by removal: the 1211 D8 ruling (2026-12-07 UTC) took the function out, [partsfoundry/pci_configuration_space#16](https://github.com/partsfoundry/pci_configuration_space/pull/16) built that, and `route_to_host_bridge` replaces it.
2. The names stand ratified: met. Every `Name:` block in the crate reads ratified (ruled 2026-11-20 UTC, [1105](../1105-pci-outside-review.md) item P1-5).
3. The crate stays standalone, or its combine question has settled: met. [1211](../1211-pci-configuration-space-release-review.md), its release review under milestone [1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface against the best in its space), reads BUILT. Its D9 (ruled B, 2026-12-07 UTC) moved the PCI `ranges` decoder into `device_tree_blob`, and `memory_window_32_bit` has left this crate.
4. The pre-release tag has soaked: met. Judged against `v0.1.0-pre.2`, at `50485b7`, which carries P2-1 (the extended capability list) and P2-3 (a simulated configuration space) of 1211 ([#19](https://github.com/partsfoundry/pci_configuration_space/pull/19)) and the MSI Message Address high register of P2-2 ([#21](https://github.com/partsfoundry/pci_configuration_space/pull/21)). `v0.1.0-pre.1` is `a83bde2`. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records.
   - 2, the weekly workflow green: met. Weekly run [47906548187](https://github.com/partsfoundry/pci_configuration_space/actions/runs/47906548187) passed at `a83bde2` (2026-12-07 UTC).
   - 3, a green dry run: met. Release run [48223716975](https://github.com/partsfoundry/pci_configuration_space/actions/runs/48223716975) at `50485b7` passed, and run [48241804269](https://github.com/partsfoundry/pci_configuration_space/actions/runs/48241804269) made `v0.1.0-pre.2`.
   - 4, the stranger test dated: met. [partsfoundry/pci_configuration_space#5](https://github.com/partsfoundry/pci_configuration_space/pull/5) set `Last run: 2026-12-01` in `docs/stranger-test.md`. That run, at `2eb2a64`
     before any tag, passed with no false claim found. The same pull request fills the README and
     rustdoc gaps it found. Its appendix lists four interface questions for the maintainers.
   - 5a, nife pinned at the tag: met. Every nife manifest that depends on the crate (`kernel`, `crates/machine_discovery`, `crates/jh7110_pci_express`, `crates/driver_process_contract`) pins `rev` at `50485b7` with `version = "0.1.0-pre.2"` beside it, and `Cargo.lock` and `fuzz/Cargo.lock` resolve to the same commit (read 2026-12-12 UTC at nifeos/nife main).
   - 5b, the semver check against the tag: met. `cargo semver-checks --baseline-rev v0.1.0-pre.2 --release-type minor` passed 202 checks (58 skipped) at `2cf05de`, the head of the crate's `main`, and no check failed (run 2026-12-12 UTC). Against `v0.1.0-pre.1` it passed 202 checks at `c5e74d0`.
   - 5c, no proposed break: met. Every door of [1211](../1211-pci-configuration-space-release-review.md) has its ruling and its build. The last item of [the milestone](../1105-pci-outside-review.md), the `intx_interrupt_number` bridge route, the crate removed, and `route_to_host_bridge` replaces it.

## Published

The crate is on crates.io at 0.1.0, published on 2026-12-14 (UTC) with the first-publish token.
`github:partsfoundry:crate-maintainers` is its owner beside calef. nife consumes it by version:
`kernel`, `crates/machine_discovery` and `crates/driver_process_contract` state
`pci_configuration_space = "0.1.0"`, and `Cargo.lock` records the registry checksum
([nifeos/nife#4944](https://github.com/nifeos/nife/pull/4944)).
[The crate move](../../../notes/crate-move.md)'s step 19 has landed: crates.io requires trusted publishing for the crate, and the `crates-io` environment no longer holds the first-publish token (checked 2026-12-20 UTC, [partsfoundry/pci_configuration_space#64](https://github.com/partsfoundry/pci_configuration_space/issues/64)).

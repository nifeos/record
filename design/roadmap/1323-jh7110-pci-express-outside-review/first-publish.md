---
crate: jh7110_pci_express
repository: partsfoundry/jh7110_pci_express
review: met
names: met
combine: met
soak: open
next: Soak v0.1.0-pre.2 as nifeos/nife#4852 pins it, then the weekly workflow and the semver check run against it
hold_dependency: ../1105-pci-outside-review/first-publish.md
---
# First publish

An appendix to [the milestone](../1323-jh7110-pci-express-outside-review.md). It lists the four conditions of [the publishing rule](../../../notes/first-publish.md), each met or open with its source.

1. The outside review has closed: met. [The milestone](../1323-jh7110-pci-express-outside-review.md) records every finding that comes before 0.1.0 as Done. The milestone reads PARTIAL only for item 1, which is the dependency hold below, and item 9, which waits on the 1.0 release. [partsfoundry/jh7110_pci_express#3](https://github.com/partsfoundry/jh7110_pci_express/pull/3) lists the first mutation run's equivalent survivors (item 10). [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8) builds items 2, 3, 5 and 6 and the first two parts of item 4. [partsfoundry/jh7110_pci_express#9](https://github.com/partsfoundry/jh7110_pci_express/pull/9) builds option A of [item 4's decision](../1323-jh7110-pci-express-outside-review.md#decisions), ruled 2026-12-13 (UTC): `configure` returns `Result<Forwarding, ConfigureError>`, and `Configured` is gone. Mutation run [49088338257](https://github.com/partsfoundry/jh7110_pci_express/actions/runs/49088338257) passed at `e25b9dd`. [partsfoundry/jh7110_pci_express#14](https://github.com/partsfoundry/jh7110_pci_express/pull/14) (merge `ae60b2f`) builds item 7 and the private fields of item 8, and item 8 has its ruling, option A of 2026-12-13 (UTC).
2. The names stand ratified: met. [partsfoundry/jh7110_pci_express#9](https://github.com/partsfoundry/jh7110_pci_express/pull/9) builds the names that the names round of 2026-12-13 (UTC) settled for `configure`: `Forwarding`, with the accessors `secondary_bus`, `subordinate_bus` and `memory_window`, and `ConfigureError`, with `Absent`, `NotABridge` and `WindowUnusable`. Item 7's register names follow the standing naming rules and [partsfoundry/jh7110_pci_express#14](https://github.com/partsfoundry/jh7110_pci_express/pull/14) applies them; item 8's choices were ruled A on 2026-12-13 (UTC), so no name or attribute of the 0.1.0 interface waits on a ruling.
3. The crate stays standalone, or its combine question has settled: met. [partsfoundry/jh7110_pci_express#12](https://github.com/partsfoundry/jh7110_pci_express/issues/12) (first publish of 0.1.0) holds the crates.io comparison, read 2026-12-13 (UTC). Its verdict is best in class by default: no crate on crates.io brings up the JH7110's PCI Express root complex or any PLDA XpressRICH bridge. It recommends that the crate stay standalone. [partsfoundry/jh7110_pci_express#13](https://github.com/partsfoundry/jh7110_pci_express/pull/13) (merge `792a77a`) adds the README section "How it differs from other crates" and `docs/compared-crates.toml`, which the template's check holds together. The ruling of 2026-12-13 (UTC) keeps the crate standalone.
4. The pre-release tag has soaked: open. Judged against `v0.1.0-pre.2`, at `808d7f9`, the merge of [partsfoundry/jh7110_pci_express#15](https://github.com/partsfoundry/jh7110_pci_express/pull/15) (the version set to 0.1.0-pre.2), on which `check`, `proofs` and `mutation` (run [49135549454](https://github.com/partsfoundry/jh7110_pci_express/actions/runs/49135549454)) passed. Release run [49136106510](https://github.com/partsfoundry/jh7110_pci_express/actions/runs/49136106510) made the tag on 2026-12-13 (UTC). The renames of partsfoundry/jh7110_pci_express#14 break a caller, so the soak of `v0.1.0-pre.1` (`e25b9dd`, release run [49089784512](https://github.com/partsfoundry/jh7110_pci_express/actions/runs/49089784512)) no longer judges the 0.1.0 interface. The [end conditions](../../../notes/crate-move.md#the-soaks-five-end-conditions):
   - 1, no path dependency and nife green: met, for every crate, as [the publishing rule](../../../notes/first-publish.md#which-crate-can-publish-next) records. nifeos/nife@b546033aaf ([nifeos/nife#4840](https://github.com/nifeos/nife/pull/4840), step 14 of [the crate move](../../../notes/crate-move.md)) deletes `crates/jh7110_pci_express`, and nife's `CI` passed on that commit.
   - 2, the weekly workflow green: open. No weekly run has yet run at the new tag.
   - 3, a green dry run: open. `cargo publish --dry-run` fails while `pci_configuration_space` is off crates.io.
   - 4, the stranger test dated: met. `docs/stranger-test.md` reads `Last run: 2026-12-12`, set by [partsfoundry/jh7110_pci_express#4](https://github.com/partsfoundry/jh7110_pci_express/pull/4).
   - 5a, nife pinned at the tag: open. nife pins `e25b9dd` (`v0.1.0-pre.1`) in its `kernel` and `crates/machine_discovery` manifests; [nifeos/nife#4852](https://github.com/nifeos/nife/pull/4852) moves both to the `v0.1.0-pre.2` commit and adapts the kernel to `BroughtUp`'s accessors.
   - 5b, the semver check against the tag: open. Judged against commits after the tag; there are none yet.
   - 5c, no proposed break: met. Items 4, 7 and 8 have their rulings and their builds, in [partsfoundry/jh7110_pci_express#9](https://github.com/partsfoundry/jh7110_pci_express/pull/9) and [partsfoundry/jh7110_pci_express#14](https://github.com/partsfoundry/jh7110_pci_express/pull/14), and no other item proposes a change to the interface before 0.1.0.

## What holds the publish

The crate takes `pci_configuration_space` from git, and that crate is not on crates.io, so `cargo publish` cannot package this one until it is. [Its first-publish appendix](../1105-pci-outside-review/first-publish.md) reads review open.

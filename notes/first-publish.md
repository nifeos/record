# The first publish of a crate

*Name: provisional. The file name says what the page holds: the rule for a crate's first publish.*

The first publish of a crate depends on that crate's own readiness, not on every crate's (ruled
2026-11-29 UTC). A crate may ask the architect for the go to publish once four conditions hold.

1. Its own outside review milestone has closed.
2. Its names stand ratified.
3. It stays standalone, or its combine question has settled.
4. Its pre-release tag has soaked.

Each first publish still needs the architect's go. The architect places the first-publish token
(step 17 of [the runbook](crate-move.md#publication-and-consumption-by-version)).

Readiness decides, and the release order of
[milestone 857](../design/roadmap/0857-crates-released-on-their-own.md#the-release-order-ruled-2026-10-27-utc)
only ranks crates that are ready at the same time (ruled 2026-12-09 UTC, option A). A crate whose
four conditions hold asks for its go even when a crate earlier in that order is held.

## How the conditions are read

The maintainer reads the conditions this way, provisionally.

- Names ratified means each public name carries a recorded ruling by calef, or the release name review
  cleared it.
- Combine question settled means milestone 1129 (the combine review: each crate's interface against the best in its space) has a verdict for that crate. The crate does not wait
  for the whole review.
- Soaked means the end conditions in
  [the runbook](crate-move.md#the-soaks-five-end-conditions) hold.
- A finding about the first-publish token is read as part of the publish step, step 17 of
  [the runbook](crate-move.md#publication-and-consumption-by-version), and not as an open finding of the outside review
  (provisional, 2026-11-30 UTC; a two-way door).
- A finding of the outside review whose change only the release pull request can make is read as
  part of step 16 of [the runbook](crate-move.md#publication-and-consumption-by-version), and not
  as an open finding. Those changes are removing `publish = false`, adding the crates.io and
  docs.rs badges and the `cargo add` line, and collapsing the pre-release changelog sections under
  the 0.1.0 heading (provisional, 2026-11-30 UTC; a two-way door).
- A bench run that a crate's milestones name before its first release holds the publish, and not
  the tag. `designware_mobile_storage` waits on the board run of milestone 1050
  (`designware_mobile_storage`: the outside review's findings land before its first release).
  The run `e1000e_ethernet` waited on, the cabled run of milestone 1057 (`e1000e`: the outside
  review's findings land before its first release), has happened. `non_volatile_memory_express` waits on the board-run items of
  milestone 1058 (`non_volatile_memory_express`: the outside review's findings land before its
  first release). `universal_serial_bus_host` waits on the xenon run of
  [milestone 1209 (the USB host crate runs on silicon)](../design/roadmap/1209-the-usb-host-crate-runs-on-silicon.md#the-publish-gate)
  (provisional, 2026-12-01 UTC; a two-way door).

## Contract crates

No contract crate publishes on its own. The eleven contract crates fold into `nifeos/moho_abi`
and publish only inside it, under ruling 03b of
[milestone 1129's contract layout](../design/roadmap/1129-crate-interfaces-best-in-class/contract-layout.md#03b-where-the-contracts-live).
That ruling also sends `boot_ladder`, `grant_plan` and `file_system_fixture` back to nife, and
`address_space_layout` has already folded, as `moho_abi::layout` (1153 D8). So none of these has a
row below.

## Keeping each crate's state

Each publishable crate's outside review milestone links a first-publish appendix. The appendix
lists the four conditions and, under the fourth, the soak's end conditions 1 to 4, 5a, 5b and 5c.
Each reads met or open, with the source that shows it: a file and line, a pull request, a run or a
tag. A pull request that changes a crate's state on any of them updates that appendix and the
crate's row below. It does so in the same pull request.

A cell reads this way.

- Condition 1 holds when the outside review milestone reads BUILT.
- Condition 2 holds when every public name the crate has built stands ratified, and no open pull
  request brings a new one.
- Condition 3 holds when a ruling keeps the crate standalone. It also holds when the crate's release
  review under milestone 1129 reads BUILT or DONE and a ruling covers each of its one-way doors.
- Condition 4 holds when every end condition holds.

## Which crate can publish next

One row per publishable crate. Each crate's appendix gives the sources.

| crate | latest tag | 1 review | 2 names | 3 combine | 4 soak | next step |
|---|---|---|---|---|---|---|
| [`byte_glob`](../design/roadmap/1092-glob-outside-review/first-publish.md) | `v0.1.0-pre.1` | met | met | met | open | Tag a pre-release that holds `f148b15` and move the nife pin to it |
| [`capability_table`](../design/roadmap/1081-capability-outside-review/first-publish.md) | `v0.1.0-pre.2` | met | open | open | met | Settle P2-3 of 1151, which keeps 3 open |
| [`designware_ethernet_quality_of_service`](../design/roadmap/1074-designware-ethernet-outside-review/first-publish.md) | `v0.1.0-pre.4` | open | met | open | open | Milestone 1201 (the shared network-driver pieces) keeps 5c open; publishing waits on a `memory_address_kinds` release |
| [`designware_mobile_storage`](../design/roadmap/1050-designware-mobile-storage-outside-review/first-publish.md) | `v0.1.0-pre.7` | open | open | open | open | Run the semver check against the tag; rule the names partsfoundry/designware_mobile_storage#2, #5 and #12 made public; publish waits on the 1050 board run |
| [`device_tree_blob`](../design/roadmap/1085-device-tree-blob-outside-review/first-publish.md) | `v0.1.0-pre.1` | met | met | met | met | The first publish, which waits its turn in the ruled order |
| [`domain_name_stub_resolver`](../design/roadmap/1087-domain-name-system-outside-review/first-publish.md) | `v0.1.0-pre.4` | met | met | met | open | Run the stranger test on `main` and land its appendix, which keeps condition 4 of the soak open |
| [`e1000e_ethernet`](../design/roadmap/1057-e1000e-outside-review/first-publish.md) | `v0.1.0-pre.6` | open | met | open | open | Measure the receive tail write of 1057's P2-4 on the I219; settle the open findings of 1145; milestone 1201 (the shared network-driver pieces) keeps 5c open; publishing waits on a `memory_address_kinds` release |
| [`extensible_host_controller_interface`](../design/roadmap/1060-extensible-host-controller-interface-outside-review/first-publish.md) | `v0.1.0-pre.5` | open | met | open | open | Tag `v0.1.0-pre.6` at `7a5724b3` on the go, move the nife pin to it and run the semver check against it; run the remaining hardware checks of 1060 (those not presented on 2026-12-02 UTC); settle P2-4 and P2-6 of 1146 |
| [`file_allocation_table`](../design/roadmap/1061-file-allocation-table-outside-review/first-publish.md) | `v0.1.0` | met | met | met | met | Published as 0.1.0; nife consumes it from crates.io (nifeos/nife@896caecc0). Steps 16 to 20 are done |
| [`generational_table`](../design/roadmap/1048-generational-table-outside-review/first-publish.md) | `v0.1.0` | met | met | met | met | Published as 0.1.0; nife consumes it from crates.io. Steps 16 to 20 are done |
| [`intrusive_queue`](../design/roadmap/1097-intrusive-queue-outside-review/first-publish.md) | `v0.1.0-pre.1` | met | met | met | met | Not published (ruled 2026-12-09 UTC); reopens if a stranger asks for it or measured demand appears ([the decision](../design/roadmap/1097-intrusive-queue-outside-review/first-publish.md#the-publish-decision)) |
| [`jh7110_clock_and_reset`](../design/roadmap/1072-jh7110-clock-and-reset-outside-review/first-publish.md) | `v0.1.0-pre.3` | open | met | open | met | Ratify the names the 1212 changes added (its names round), which keeps 1 and 3 open |
| [`jh7110_entropy`](../design/roadmap/1049-jh7110-entropy-release-review/first-publish.md) | `v0.3.0-pre.3` | open | open | met | met | Close the outside review of 1049; the names are ratified provisionally, and the architect's names round waits until the crate asks for the publish go |
| [`line_editor`](../design/roadmap/1098-line-editor-outside-review/first-publish.md) | `v0.1.0-pre.1` | met | met | met | met | Not published now; reopens if nife decides to keep `line_editor` as the editor of its prompt ([the decision](../design/roadmap/1098-line-editor-outside-review/first-publish.md#the-publish-decision)) |
| [`non_volatile_memory_express`](../design/roadmap/1058-non-volatile-memory-express-outside-review/first-publish.md) | `v0.1.0-pre.6` | open | open | open | open | Merge nifeos/nife#4344, which pins nife at the tag commit, and run the semver check against the tag; the names round for 1149's provisional names is held until work on the first publish starts |
| [`pci_configuration_space`](../design/roadmap/1105-pci-outside-review/first-publish.md) | none | open | met | open | open | Rule the doors of 1211, build its findings, fix settings drift |
| [`static_elf`](../design/roadmap/1088-elf-outside-review/first-publish.md) | none | open | met | open | open | Rule the doors of 1210, build its findings, fix settings drift |
| [`subtree_scope`](../design/roadmap/1110-subtree-scope-outside-review/first-publish.md) | none | open | open | open | open | Its placement goes to its own review, milestone 1110 (what an outside maintainer would fix in `subtree_scope`). It cannot publish before `moho_abi`, which carries `file_system_contract` |
| [`universal_serial_bus_host`](../design/roadmap/1111-usb-outside-review/first-publish.md) | `v0.1.0-pre.1` | met | met | met | open | Run the semver check against the tag; tag a pre-release that holds partsfoundry/universal_serial_bus_host#54 and land nifeos/nife#4538; publish waits on the 1209 bench run |

End condition 1 holds for every crate in the table. No manifest of nifeos/nife at `54eda688` names
one by path, and [nifeos/nife ci.yml run 46301018997](https://github.com/nifeos/nife/actions/runs/46301018997)
passed.

## From 0.x to 1.0.0

The rule in force from 2026-11-30 UTC covers to every partsfoundry library crate. A crate moves to
version 1.0.0 only when all five of these hold.

1. Real use without a break. The crate has been on crates.io for about six months, it has outside
   users, and nobody asked for a breaking change in that period.
2. The interface is complete. The crate has built or set aside the open additive items of its
   release review, it marks every public enum and struct that may grow `#[non_exhaustive]`, and its
   errors follow [decision 0329](../design/decisions/0329-one-error-convention-for-the-library-crates.md).
3. No unstable public dependency. No 0.x type appears in the public interface, unless it sits
   behind a feature whose name carries the dependency's version (`file_allocation_table`'s
   `embedded-io-07` is the model), so the crate can add a later version without a break.
4. A stated minimum supported Rust version policy. It says how far behind stable the crate
   supports, and that raising the minimum does not count as a breaking change.
5. The evidence holds across the period: the comparison tests against outside implementations
   where the crate has them, the weekly fuzzing, the Kani proofs, and the semver check against
   each 0.x release.

The reason is Cargo's semver. A 0.x minor release may break, while 1.0.0 promises no break without
a 2.0.0. The Rust API guidelines say the same about dependencies in C-STABLE: a stable crate's
public dependencies are stable. A crate that shows a 0.x type in its interface cannot keep the
promise, because the dependency may break first.

This section is about 1.0.0. The four conditions above stay the bar for the first publish, which is
a 0.x release.

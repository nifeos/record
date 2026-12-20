---
status: PARTIAL
raised: 2026-11-25
milestone_dependencies: none
decision_dependencies: unwritten
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 1129. The combine review: each crate's interface against the best in its space

The number, title and slug are provisional. The branch that wrote this block is
`milestone/1129-crate-interfaces-best-in-class`.

The publishing rule ([the first-publish note](../../notes/first-publish.md)) names a combine question that no block defines. Step 11a of
[the crate move](../../notes/crate-move.md) says the combine review checks each crate's outside
review. A search of the record on 2026-11-25 (UTC) for "combine review" finds those two places and
[1050's prior-art appendix](1050-designware-mobile-storage-outside-review/prior-art.md), which
lists four questions for it, and nothing else. This block is that review.

It is also wider than the hold asks. The outside reviews (milestones 1048 to 1113) set a floor. A
stranger builds, tests and proves the crate from its README, and the documents match the code. The
names follow [design/naming.md](../naming.md), and nothing one-way ships that a later release must
take back. They did not ask whether the interface is the best one in its space. This block asks
that of every crate, against the strongest existing crate or system doing the same job, because
the interface bounds the implementation behind it. An interface that forces a copy, an allocation,
a lock or a runtime check caps every later implementation at that cost.

What drives it: the first crates.io publish of each crate, which the hold already waits on. What
it saves: a breaking version for every interface gap found after a stranger depends on the crate,
and a second pass over the same crates to decide what they share.

Reuse: the outside review milestones and their review packages in
[notes/crate-reviews/](../../notes/crate-reviews/), with every name they ratified;
`script/review-status`, which counts each crate's findings; `script/stranger-test`; each crate's
own benchmarks and Kani harnesses; the crates.io API for the demand figures. No new tool.

## Goal

Each crate publishes at 0.1.0 with an interface no comparator beats on an axis that matters to its
users, or with a recorded reason where one does. The crates share one convention wherever they
solve the same problem, decided once. Every one-way door either finding leaves open has a ruling
before the first publish.

## The crates

The scope is the 32 crates the table lists, each with its outside review as the baseline. On 2026-12-20 (UTC), 18 of them are repositories in the partsfoundry organization, among them `line_editor`. Four of the 18 carry a longer name: `designware_ethernet` is `designware_ethernet_quality_of_service`, `e1000e` is `e1000e_ethernet`, `domain_name_system` is `domain_name_stub_resolver` and `universal_serial_bus` is `universal_serial_bus_host`. The other 14 resolve to no partsfoundry repository. One of them, `byte_sink_contract`, is part of `moho_abi` and publishes with it, so it has no first publish of its own. The table keeps each review's baseline under the name the review used.

| crate | baseline | crate | baseline |
|---|---|---|---|
| `address_space_layout` | 1076 | `file_system_contract` | 1090 |
| `block_roster_contract` | 1059 | `generational_table` | 1048 |
| `boot_ladder` | 1078 | `grant_contract` | 1094, package `grant-contract.md` |
| `byte_glob` | 1092 | `grant_plan` | 1094 |
| `byte_sink_contract` | 1079 | `interfaces_note` | 1096 |
| `capability_table` | 1081 | `intrusive_queue` | 1097 |
| `clock_contract` | 1083 | `jh7110_entropy` | 1049 |
| `counter_frequency_contract` | 1073 | `line_editor` | 1098 |
| `designware_ethernet` | 1074 | `non_volatile_memory_express` | 1058 |
| `designware_mobile_storage` | 1050 | `program_argument_contract` | 1106 |
| `device_tree_blob` | 1085 | `terminal_contract` | 1098, package `terminal-contract.md` |
| `domain_name_system` | 1087 | `universal_serial_bus` | 1111 |
| `e1000e` | 1057 | `entropy_contract` | 1071 |
| `environment_contract` | 1089 | `extensible_host_controller_interface` | 1060 |
| `file_allocation_table` | 1061 | `jh7110_clock_and_reset` | 1072 |
| `pci_configuration_space` | 1105 | `static_elf` | 1088 |

Three are outside it. `file_system_fixture` is test data that never publishes. `rsext4` forks a
published crate, and its interface belongs to its upstream. A finding against it becomes an
upstream submission, which the architect reads in full before anyone files it. A crate that moves to
partsfoundry later joins at its move, in its place in the order below.

`grant_contract` and `terminal_contract` split out of the crates that 1094 and 1098 reviewed and
have no outside review milestone of their own. Their reviews here also check the floor the outside
reviews set.

## The baseline, and the release-review rule

The outside reviews and the names they ratified are the starting point, and this block re-raises
neither. One rule reopens a name: the release review checks a name ratified before a later naming rule
against the rules in force at release ([notes/crate-reviews.md](../../notes/crate-reviews.md)). This review is
that release review, so it lists each such name with a recommended replacement. Every other
ratified name stays, and a finding that would rename one says so as a one-way door, with the
comparator evidence, for the architect.

## Per crate: what the review does

### Choose the comparators by measurement

For each crate the review names its comparators and records, for each one, the version read, total
downloads, downloads in the last 90 days, the count of reverse dependencies, the date it was last
updated, and the date measured (UTC). It takes the numbers from the crates.io API
(`/api/v1/crates/<name>` and `/api/v1/crates/<name>/reverse_dependencies`) on the day the review
runs.

- Up to three Rust crates that solve the problem a stranger would choose this crate for, ranked by
  90-day downloads. A crate that solves a neighboring problem may stand in the table, marked as a
  neighbor, but it does not rank.
- The crates this one should integrate with, measured the same way and listed apart: the traits it
  might implement or accept, such as `embedded-hal`, `embedded-io`, `rand_core`, `smoltcp`'s
  device traits or `core::fmt::Write`.
- Where no Rust comparator in the same problem draws 10,000 downloads in 90 days, the best-known
  system outside Rust that solves it (a C library, an operating system's driver, a specification's
  reference code), read at a named version or commit.

The first measurement, which sets the order below, is in
[the demand appendix](1129-crate-interfaces-best-in-class/demand.md).

### Compare the public interface

The review reads each comparator's documentation and source at the version measured, and compares
the crate on each axis below that applies, saying for each which side is better and why:

1. Misuse made unrepresentable: newtypes, typestate, private fields, sealed traits, and which
   wrong calls the compiler refuses on each side.
2. Errors: one type or several, whether each is an enum a caller can match, whether it implements
   `core::fmt::Display` and `core::error::Error`, and whether a caller can recover the input that
   failed.
3. `no_std` and `alloc`: what works with neither, what each feature adds, and whether a feature
   changes a signature.
4. Borrowing against owning: whether a parse borrows its input, whether a result can outlive it,
   and every copy or allocation the interface forces.
5. Iteration: whether sequences are iterators with the standard adapters, and what they yield.
6. Ecosystem traits: the integration crates above, plus `core::fmt`, `Default`, `From` and
   `TryFrom`, `Hash` and `Ord` where the type is a value.
7. The [Rust API Guidelines checklist](https://rust-lang.github.io/api-guidelines/checklist.html),
   all 54 items, each marked met, not met or not applicable, with the item code.
8. Documentation shape: the crate-level page, an example on every public item a caller starts
   from, a failure section on every fallible function, and what a stranger needs to read before the
   first call, against the comparator's.
9. Measured performance, where the interface shapes it: a benchmark of the crate and its leading
   comparator on the same input and the same machine, with the command, the machine type, both
   numbers and what each includes. The review marks a measurement it did not run as not run, and never estimates one.

### Write the findings

The output for each crate is one proposed roadmap block titled "`<crate>`: the release review's
findings", in the outside reviews' form, so `script/review-status` counts it. Each finding carries
a priority, the evidence (the comparator, its version, the file or item read), the change, the door
and the effort. P0 blocks the crate's 0.1.0 interface and its first publish. P1 lands before the
first release. P2 may follow. The block lists its one-way doors apart, after the findings, each
with a recommendation, so the architect rules them one at a time. It carries a prior-art table of
its comparators with the numbers above, and a section on what the crate does better than each.
Text filed into a crate's own repository never names nife.

Each finding states whether the reviewer verified it in the source or inferred it. A possible vulnerability
goes to the maintainer alone and stays out of the block.

## Across crates: what they share

Some shapes recur, and the crates share each one or differ on purpose, decided once. The counts
below are from [the census](1129-crate-interfaces-best-in-class/census.md), which step 1 made on
2026-11-26 (UTC) at a named commit of each crate's `main`. It gives each count's command, and a
reading where a grep could not decide.

| shape | today | the question |
|---|---|---|
| Errors | 17 crates have an error type. Of those, 8 implement `core::error::Error` on every one, 1 on two of its three, and 8 on none; the other 12 have no error type, and `file_system_contract` returns a raw `i32` | one convention: an enum per operation or per crate, `Display` and `core::error::Error` always, the input that failed carried or not; settled by [decision 0329](../decisions/0329-one-error-convention-for-the-library-crates.md), option A |
| DMA regions | three traits named `DirectMemoryAccessRegion`, in `designware_ethernet`, `designware_mobile_storage` and `e1000e`; offsets are `u64`, `u32` and `u64`, and the barrier is a method of the DMA trait in one crate and of `Tails` in the other two | ruled 2026-12-01 (UTC): each driver keeps its own `unsafe trait`, which reports its own bus address, for 0.1.0, and [milestone 1206 (one direct memory access region trait for the drivers)](1206-one-direct-memory-access-region-trait-for-the-drivers.md) builds one shared trait in its own crate |
| Doorbells and tails | two `Tails` traits and two `Hardware` traits, in `designware_ethernet` and `e1000e`; `non_volatile_memory_express` and `extensible_host_controller_interface` compute doorbell offsets with a function and declare no trait | one register-access shape for ring drivers, or each its own; input from [1145 D5](1145-e1000e-release-review.md#one-way-doors) (ruled 2026-11-30 UTC): adopt `Tails` for the two ring drivers, `e1000e` and `designware_ethernet`, and `FlushSupport` stays `e1000e`'s own |
| Register access | three crates declare a trait that reads and writes a register by offset (`designware_ethernet::Hardware`, `e1000e::Hardware` and `designware_mobile_storage::RegisterWindowAndClock`); none depends on `tock-registers` or `safe-mmio`, and none makes a volatile access in library code | a shared shape, against `tock-registers` and `safe-mmio`; ruled 2026-11-29 (UTC) for `e1000e`: `u32` offsets, as the other two take (`partsfoundry/e1000e_ethernet@210c1eaf`), and the shared shape stays open |
| Byte sinks and sources | two crates declare a byte trait (`line_editor`'s `Sink`; `file_allocation_table`'s `SectorDevice` and `WritableSectorDevice`); one depends on `embedded-io`, through the optional `embedded-io-07` feature; none implements or accepts `core::fmt::Write` in library code | ruled 2026-12-20 (UTC): `file_allocation_table`'s optional, off-by-default `embedded-io-07` feature stays the only `embedded-io` adapter for 0.1.0; no crate implements or accepts `core::fmt::Write` for 0.1.0, and one can join later as an addition; no public interface requires `embedded-io`, because a 0.x dependency in a public interface forces a breaking release for each of its major versions; a further adapter waits until a second crate needs one, as the feature-names ruling does; `line_editor` is `publish = false`, and [partsfoundry/line_editor#32](https://github.com/partsfoundry/line_editor/issues/32) holds the conditional adapter; `byte_sink_contract` folds into `moho_abi` (milestone 1017), so it gets no adapter |
| Feature names | two crates declare features: `simulator` and `embedded-io-07` (with an empty `default`); 27 declare none | one naming rule for features, and for a feature that names a dependency's version; ruled 2026-11-29 (UTC) to wait until a second adapter feature exists in partsfoundry, with `embedded-io-07` standing meanwhile |
| Contract crates | 12 crates export an `INTERFACE_ID`, and 5 of those also export a `MAGIC`, as a `u64` in two and a `[u8; 8]` in three; their encode and decode entry points have no common spelling | one layout: magic, version, interface identity, the request builder, the decoder and its refusals, in the same places and spellings; ruled ([step 14](1129-crate-interfaces-best-in-class/contract-layout.md)) |
| Simulators | `designware_mobile_storage` is the one crate that exports one, as a feature; `designware_ethernet` and `e1000e` keep theirs behind `#[cfg(test)]`, and `extensible_host_controller_interface` has a fake in an example | whether every driver ships its test double, and under one feature name; the name `simulator` is ruled for any partsfoundry driver that exports one ([1142](1142-designware-mobile-storage-release-review.md) D5), and the rest stays open |

Each question becomes one decision. The maintainer brings it once lanes have reviewed the crates
it touches, with those reviews as its evidence. A crate reviewed before a shared decision gets a finding that follows
it. A shared shape that becomes its own crate is a new name and a new repository, and each is the
architect's call.

## The order

By measured demand: the crates a stranger is most likely to adopt come first, so the reviews that
matter most land soonest and the work runs a few crates at a time. Demand is the 90-day download
count of a crate's leading comparator, from [the demand appendix](1129-crate-interfaces-best-in-class/demand.md).
Crates with no Rust comparator follow, grouped so that one lane sees the crates that should share a
layout.

Each lane reviews three crates, and two lanes run at a time. Each lane is a fresh-context agent the
maintainer launches on the most capable model available. It is never a lane that wrote,
extracted or reviewed the crate before, and it does not read the crate's own lanes' reports. It
reads the crate repositories and writes nothing to them: no push, no pull request, no issue, no
tag.

1. **Done.** [The census](1129-crate-interfaces-best-in-class/census.md), one lane, before any
   review: every shape in the table above, counted in each crate at a named commit, with the
   command that counted it.
2. Lane A: `byte_glob`, `generational_table`, `domain_name_system`. Done: [1134](1134-byte-glob-release-review.md), [1135](1135-generational-table-release-review.md), [1136](1136-domain-name-system-release-review.md).
3. Lane B: `line_editor`, `intrusive_queue`, `designware_mobile_storage`. Done: [1140](1140-line-editor-release-review.md), [1141](1141-intrusive-queue-release-review.md), [1142](1142-designware-mobile-storage-release-review.md).
4. Lane C: `file_allocation_table`, `device_tree_blob`, `e1000e`. Done: [1143](1143-file-allocation-table-release-review.md), [1144](1144-device-tree-blob-release-review.md), [1145](1145-e1000e-release-review.md).
5. Lane D: `extensible_host_controller_interface`, `designware_ethernet`, `universal_serial_bus`. Done: [1146](1146-extensible-host-controller-interface-release-review.md), [1147](1147-designware-ethernet-release-review.md), [1148](1148-universal-serial-bus-release-review.md).
6. The first shared decisions, once lanes A to D finish: errors, DMA regions, doorbells and
   tails, register access, byte sinks, feature names and simulators. **Partly done**: see the
   table above and Follow-on.
7. Lane E: `non_volatile_memory_express`, `jh7110_entropy`, `capability_table`. Done: [1149](1149-non-volatile-memory-express-release-review.md), [1150](1150-jh7110-entropy-release-review.md), [1151](1151-capability-table-release-review.md).
8. Lane F: `interfaces_note`, `address_space_layout`, `boot_ladder`. Done: [1152](1152-interfaces-note-release-review.md), [1153](1153-address-space-layout-release-review.md), [1154](1154-boot-ladder-release-review.md).
9. Lane G: `grant_plan`, `grant_contract`, `program_argument_contract`. Done: [1155](1155-grant-plan-release-review.md), [1156](1156-grant-contract-release-review.md), [1157](1157-program-argument-contract-release-review.md).
10. Lane H: `block_roster_contract`, `byte_sink_contract`, `clock_contract`. Done: [1158](1158-block-roster-contract-release-review.md), [1159](1159-byte-sink-contract-release-review.md), [1160](1160-clock-contract-release-review.md).
11. Lane I: `counter_frequency_contract`, `entropy_contract`, `environment_contract`. Done: [1161](1161-counter-frequency-contract-release-review.md), [1162](1162-entropy-contract-release-review.md), [1163](1163-environment-contract-release-review.md).
12. Lane J: `file_system_contract`, `terminal_contract`. Done: [1164](1164-file-system-contract-release-review.md), [1165](1165-terminal-contract-release-review.md).
13. Lane K: `static_elf`, `pci_configuration_space`, `jh7110_clock_and_reset`. Done: [1210](1210-static-elf-release-review.md), [1211](1211-pci-configuration-space-release-review.md), [1212](1212-jh7110-clock-and-reset-release-review.md).
14. The contract-crate layout decision, in five parts: see
    [the contract layout appendix](1129-crate-interfaces-best-in-class/contract-layout.md).

The first 29 review blocks exist: five BUILT (1134, 1135, 1136, 1140, 1153), the rest PARTIAL.

## Gating

Provisional (maintainer, 2026-11-25 UTC):

- It blocks each crate's first crates.io publish, as the hold already does. The publish waits
  until that crate's block has every P0 finding Done and every one-way door ruled. It also waits
  for a ruling on every shared decision that touches the crate.
- It blocks each crate's 0.1.0 interface the same way: a crate's tag at 0.1.0 waits for its P0
  findings. Pre-release tags (`0.1.0-pre.N`) do not wait.
- It does not block implementation work behind an unchanged interface: a fix, a proof, a test or a
  speedup that changes no public item lands as before.

## Prior art

How other projects review an interface before they promise it is in
[the prior-art appendix](1129-crate-interfaces-best-in-class/prior-art.md). In short, the Rust
library team's 2017 blitz evaluated sixteen crates against the API Guidelines before their 1.0s.
It took one crate at a time, with a lead and a public write-up. Tokio shipped 0.3 as a 1.0 beta and
took pre-1.0 dependencies out of its public interface. embedded-hal 1.0 removed the traits generic
drivers could not use and gave every error a kind from one fixed set. This block takes the
blitz's shape (a checklist, one crate at a time, findings filed as discrete items), Tokio's rule on
public dependencies, and embedded-hal's error convention as one candidate for the shared decision.
It differs in measuring each crate against named comparators, which none of them did.

## Follow-on

- **Outstanding.** Step 14's contract layout is ruled and waits on its build and the fold.
- **Outstanding.** Three are ruled in part: doorbells for `non_volatile_memory_express` and
  `extensible_host_controller_interface`, the shared register access shape, and simulators (the
  name only). Feature names wait for a second adapter feature; milestone 1206 builds the
  shared region trait.
- **Outstanding.** Open P0 findings and one-way doors sit in the review blocks. Checked by running
  `script/review-status`.

## Done when

1. The census exists, with each count and the command and commit that produced it.
2. Each of the 32 crates has a proposed block titled "`<crate>`: the release review's findings",
   and `script/review-status` lists it.
3. Each block names its comparators with version, total and 90-day downloads, reverse
   dependencies, last update and the date measured, and marks the 54 API Guidelines items.
4. Each block either records a measured benchmark against its leading comparator or says why the
   interface does not shape performance, and marks any benchmark it did not run as not run.
5. Each block lists its one-way doors apart, each with a recommendation.
6. Every shared question in the table above has a decision recorded, and each crate it touches has
   a finding that follows it.
7. `script/review-status` shows no open P0 in any of the 32 blocks, and the architect has ruled
   every one-way door they list.

## BUGS

- The demand measure counts downloads of the leading comparator, which measures the space, not the
  crate's chance in it. A crate in a crowded space may rank high and still find fewer users than one
  in an empty space.
- Downloads include continuous integration traffic, so they overstate users. Reverse dependencies
  count published crates only.
- The census counts are greps at one commit per crate, with a reading where a grep could not decide. A crate that changes afterward changes them, and a name the grep patterns do not match is missed.
- `rsext4` stays outside the bar, so its interface is the upstream's whatever this review finds.

## Index row

The combine review that the publishing hold names, widened to a best-in-class bar. A lane compares each
crate's interface with its strongest comparators, chosen by measured downloads, on the API
Guidelines and the axes that matter, and its findings land as a release review block with one-way
doors apart. The maintainer and the architect decide once the shapes the crates share: errors, DMA
regions, register access, feature names and contract layout. Lanes of three crates run in order of measured demand, and the
review blocks each crate's first publish and 0.1.0 interface, provisionally.

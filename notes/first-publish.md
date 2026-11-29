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

## How the conditions are read

The maintainer reads the conditions this way, provisionally.

- Names ratified means each public name carries a recorded ruling by calef, or the release name review
  cleared it.
- Combine question settled means milestone 1129 (the combine review: each crate's interface against the best in its space) has a verdict for that crate. The crate does not wait
  for the whole review.
- Soaked means the end conditions in
  [the runbook](crate-move.md#the-soaks-five-end-conditions) hold.
- Contract crates never publish, so the bar does not apply to them.

## Keeping each crate's state

Each publishable crate's outside review milestone carries a *First publish* section. It lists the
four conditions and, under the fourth, the soak's end conditions 1 to 4, 5a, 5b and 5c, each met or
open with the source that shows it: a file and line, a pull request, a run or a tag. A pull request
that changes a crate's state on any of them updates that section, and the crate's row below, in the
same pull request.

A cell reads this way.

- Condition 1 is met when the outside review milestone is DONE.
- Condition 2 is met when every public name the crate has built stands ratified, and no open pull
  request brings a new one.
- Condition 3 is met when the crate is ruled standalone, or when its release review under milestone
  1129 is BUILT or DONE and its one-way doors are ruled.
- Condition 4 is met when every end condition is met.

## Which crate can publish next

One row per publishable crate. Each crate's *First publish* section gives the sources.

| crate | latest tag | 1 review | 2 names | 3 combine | 4 soak | next step |
|---|---|---|---|---|---|---|
| [`address_space_layout`](../design/roadmap/1076-address-space-map-outside-review.md#first-publish) | none | open | open | open | open | Build the 1153 findings, then tag |
| [`boot_ladder`](../design/roadmap/1078-boot-ladder-outside-review.md#first-publish) | none | open | open | open | open | Build the 1154 findings, then tag |
| [`byte_glob`](../design/roadmap/1092-glob-outside-review.md#first-publish) | none | open | open | open | open | Rule the 1134 doors, run the stranger test, then tag |
| [`capability_table`](../design/roadmap/1081-capability-outside-review.md#first-publish) | none | open | open | open | open | Build the 1151 findings, run the stranger test, then tag |
| [`designware_ethernet`](../design/roadmap/1074-designware-ethernet-outside-review.md#first-publish) | `v0.1.0-pre.2` | open | open | open | open | Rule names and doors of 1147, tag again, move the nife pin |
| [`designware_mobile_storage`](../design/roadmap/1050-designware-mobile-storage-outside-review.md#first-publish) | `v0.1.0-pre.4` | open | open | open | open | Rule the 1142 doors, fix settings drift, move the nife pin |
| [`device_tree_blob`](../design/roadmap/1085-device-tree-blob-outside-review.md#first-publish) | none | open | open | open | open | Rule the 1144 doors, run the stranger test, then tag |
| [`domain_name_system`](../design/roadmap/1087-domain-name-system-outside-review.md#first-publish) | `v0.1.0-pre.1` | open | met | open | open | Rule the five 1136 doors, tag again |
| [`e1000e`](../design/roadmap/1057-e1000e-outside-review.md#first-publish) | `v0.1.0-pre.5` | open | open | open | open | Rule the 1145 names, tag again, pin nife at the tag commit |
| [`extensible_host_controller_interface`](../design/roadmap/1060-extensible-host-controller-interface-outside-review.md#first-publish) | `v0.1.0-pre.5` | open | open | open | open | Rule the 1146 doors, bump the template, move the nife pin |
| [`file_allocation_table`](../design/roadmap/1061-file-allocation-table-outside-review.md#first-publish) | `v0.1.0-pre.4` | open | open | met | open | Land nife#4226 and #71, ratify `Cluster`, close 1061 (P0-3) |
| [`generational_table`](../design/roadmap/1048-generational-table-outside-review.md#first-publish) | `v0.1.0-pre.5` | open | open | open | open | Land #33 and ratify its names, tag again, move the nife pin |
| [`grant_plan`](../design/roadmap/1094-grant-plan-outside-review.md#first-publish) | none | open | open | open | open | Build the 1155 findings, run the stranger test, then tag |
| [`interfaces_note`](../design/roadmap/1096-interfaces-note-outside-review.md#first-publish) | none | open | open | open | open | Build the 1152 findings, run the stranger test, then tag |
| [`intrusive_queue`](../design/roadmap/1097-intrusive-queue-outside-review.md#first-publish) | none | open | open | open | open | Rule the 1141 doors and names, then tag |
| [`jh7110_clock_and_reset`](../design/roadmap/1072-jh7110-clock-and-reset-outside-review.md#first-publish) | `v0.1.0-pre.1` | open | met | open | open | Add it to milestone 1129, start the weekly workflow |
| [`jh7110_entropy`](../design/roadmap/1049-jh7110-entropy-release-review.md#first-publish) | `v0.3.0-pre.2` | open | met | open | open | Build the 1150 findings, bump the template |
| [`line_editor`](../design/roadmap/1098-line-editor-outside-review.md#first-publish) | none | open | open | open | open | Rule the 1140 doors, run the stranger test, then tag |
| [`non_volatile_memory_express`](../design/roadmap/1058-non-volatile-memory-express-outside-review.md#first-publish) | `v0.1.0-pre.5` | open | open | open | open | Build the 1149 findings, pin nife at the tag commit |
| [`pci_configuration_space`](../design/roadmap/1105-pci-outside-review.md#first-publish) | none | open | met | open | open | Add it to milestone 1129, start the weekly workflow and the stranger test |
| [`static_elf`](../design/roadmap/1088-elf-outside-review.md#first-publish) | none | open | met | open | open | Add it to milestone 1129, start the weekly workflow and the stranger test |
| [`subtree_scope`](../design/roadmap/1110-subtree-scope-outside-review.md#first-publish) | none | open | open | open | open | Ratify its name, add it to milestone 1129, start the weekly workflow |
| [`universal_serial_bus`](../design/roadmap/1111-usb-outside-review.md#first-publish) | none | open | open | open | open | Rule the 1148 doors and `DescriptorError`, run the stranger test, then tag |

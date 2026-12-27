# 1346 appendix: the names

An appendix to [the milestone](../1346-ethernet-physical-layer-device-release-review.md). It lists the names this review sends to the names round.

The crate name `ethernet_physical_layer_device` stands ratified on 2026-12-08 (UTC). The names ruled in [the 1201 names appendix](../1201-shared-network-driver-pieces/names.md) stand.

The names that appendix leaves provisional are every name in its [Register types and their fields](../1201-shared-network-driver-pieces/names.md#register-types-and-their-fields) section. That section leaves the nine register types with their accessors, four of the five register enums, and the aliases and uses of `Role` provisional. Door G5b group 3b ruled `Role`'s name and variants. The section also leaves `PhysicalLayerDeviceId` with its accessors and `AUTONEGOTIATION_EXPANSION_REGISTER`.

The review finds that none contradicts the naming rules in force, recommends keeping all of them, and sends them to the names round.

The names the P2 items would add stay provisional for the same round: the re-export adds none. P2-2 adds a public decode name. P2-3 adds reset, probe and advertisement helper names. P2-4 and P2-6 add no public item name. P2-5 adds the optional feature name `defmt`, which waits for the shared ruling of 2026-11-29 (UTC).

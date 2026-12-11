# The contract crates leave in this order: what the two pilots prove

[The proposal](../1017-the-contract-crates-leave-in-this-order.md) holds the order and the policy. This appendix says what each pilot shows.

`jh7110_entropy` stays the leaf pilot (milestone 818 (`jh7110_entropy`: proven JH7110 TRNG logic,
released on its own)). It proves a leaf crate builds from its own repository and nife pins it by `rev`. It does not prove the contract case: no
consumer outside nife, so no two pins must agree, and no version check has refused a real mismatch
across the boundary. `moho_abi`'s block roster module proves both once `disk-tools` leaves.

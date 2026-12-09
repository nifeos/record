# The fold

An appendix to [the milestone](../1160-clock-contract-release-review.md). In place of a publish, [journey 5](../../journeys/05-crates-released-on-their-own.md) ends `clock_contract` with its fold into `moho_abi`.

The fold made it `moho_abi::clock` at `nifeos/moho_abi@970fd07`, keeping id 8, with rulings 03a and 03c to 03e built, and takes `OPERATION_SHIFT` from the crate root (nifeos/moho_abi#36 defined it there once; nifeos/nife#4537 takes it from there). nife takes the module from `moho_abi` since `nifeos/nife@5bad125` (nifeos/nife#4386).

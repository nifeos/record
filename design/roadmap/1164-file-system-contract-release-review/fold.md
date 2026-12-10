# The fold

An appendix to [the milestone](../1164-file-system-contract-release-review.md). In place of a publish, [journey 5](../../journeys/05-crates-released-on-their-own.md) ends `file_system_contract` with its fold into `moho_abi`.

The fold made it `moho_abi::block` and `moho_abi::file_system` at `nifeos/moho_abi@507eaa0`, keeping ids 14 and 15, with rulings 03a and 03c to 03e built; `file_system_fixture` is back in nife, unpublished. nife takes both modules from `moho_abi` since `nifeos/nife@e4eb38a` (nifeos/nife#4563), and the repository is archived. Opcode 0 is free in the crate (its verb table runs from `OPEN`, 1, to `NARROW`). The reservation of operation 0 in every message contract (proposal [every message contract answers which versions it serves](../proposals/every-message-contract-answers-which-versions-it-serves.md), merged in record#491) lands in the `file_system` module of `moho_abi` (nifeos/moho_abi#49), so the fold takes it from `moho_abi`.

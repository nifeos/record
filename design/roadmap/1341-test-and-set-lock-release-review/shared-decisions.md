# Evidence for the shared decisions

An appendix to [the release review of `test_and_set_lock`](../1341-test-and-set-lock-release-review.md):
what the crate shows for each shared decision of [milestone 1129 (the combine review: each crate's
interface against the best in its space)](../1129-crate-interfaces-best-in-class.md).

## Errors

Not applicable: the crate exports no error type. `try_lock` answers `Option<SpinLockGuard>` for
the one cause, another holder. Rule 1 of [§329 (one error convention for the library crates)](../../decisions/0329-one-error-convention-for-the-library-crates.md)
leaves an absence with one cause to `Option`. `spin`, `spinning_top` and `lock_api` also answer
`Option` from `try_lock`; `std::sync::Mutex` adds poisoning because the standard library unwinds
across locks.

## DMA regions, doorbells and tails

Not applicable: the crate touches no direct memory access path, ring, doorbell or tail.

## Register access

Not applicable: the crate reads no register and declares no register trait.

## Byte sinks and sources

Not applicable: the crate has no byte sink or source trait and no `embedded-io` adapter.

## Feature names

None declared. `cfg(loom)` is a build condition, not a Cargo feature, and P1-3 adds no feature.

## Simulators

None. The crate exports no simulator.

## Contract layout

Not applicable: the crate exports no interface identity, magic or wire format.

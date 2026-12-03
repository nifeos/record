# Evidence for the shared decisions

An appendix to [the release review of `file_system_contract`](../1164-file-system-contract-release-review.md):
what it shows for each shared decision of [milestone
1129](../1129-crate-interfaces-best-in-class.md) (the combine review: each crate's interface
against the best in its space).

- DMA regions, doorbells and tails, and register access do not touch this crate: not applicable.
- Byte sinks and sources. The crate declares no trait. Every encoder writes into a `&mut [u8]`
  and returns the bytes used or `None`. The evidence points to plain slices in a contract, and
  to any trait in the client library.
- Feature names. The crate declares none. `russh-sftp` has `async-trait`, named for the crate
  it turns on, and `raw-string`.
- Simulators. The crate ships none. Its repository keeps test data in a second crate that never
  publishes, a third shape beside a feature and a test module.

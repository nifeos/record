# The contract layout: how a contract crate states its identity, where it lives, and its words

An appendix to [the milestone](../1129-crate-interfaces-best-in-class.md), for step 10. The
architect ruled the contract-crate layout in five parts, 03a to 03e, one at a time, and a
follow-up to 03d. The layout is a convention for
`moho_abi`'s contracts, not a gate on any publish.

## 03a: identity and version

Ruled 2026-12-01 (UTC): version A and magic A.

- A contract's `VERSION: u32` is a pair. The breaking part sits in bits 31 to 16. The additions
  part sits in bits 15 to 0 and stays at zero until a later ruling opens it.
- So every change a peer can see raises the breaking part, an addition included. This reverses
  question 4 (b) of [milestone 979 (interfaces a peer can check)](../0979-version-carrying-interfaces.md).
- Every other contract is `1 << 16`, and so are `moho_abi::blank_disk` and nife's ten own interfaces
  (ids 4, 7, 10, 11, 19, 20, 22, 23, 24 and 26). `program_argument_contract` is `2 << 16`, and
  `file_system_contract` has `file_system::VERSION` at `2 << 16` and `block::VERSION` at `1 << 16`.
- The doc beside `VERSION` lists every number a second party compiles in. `VERSION` rides in no
  message, only in the `INTERFACES` note.
- A magic is `MAGIC: [u8; 8]`, whose bytes read the name on every target. Its version digits are
  the breaking part.
- `clock_contract`'s magic becomes `*b"CLOCKv01"`. Its atomic loads use
  `MAGIC_WORD: u64 = u64::from_ne_bytes(MAGIC)`.
- `block_roster_contract`'s magic becomes `*b"blkrosv1"`, and its bytes stay the same.
- In `interfaces_note`, the descriptor's format word becomes a constant of its own and stays a
  plain 2. Interface 21's `VERSION` becomes `2 << 16`.
- A wire break raises `VERSION` and the Cargo minor together, under the version policy of
  milestone 1017 (the contract crates leave in this order).
- The new spellings are provisional, for 1152's names round.

It settles these doors:
- 1152 D5, the version half;
- 1156 D9 and 1157 D6;
- 1159 D5, and the identity half of 1159 D8;
- 1160 D6;
- 1161 D4 (the version half), 1161 D6 and 1161 D7;
- 1163 D8, and the identity half of 1158 D6 and 1163 D6;
- 1164 D5;
- 1165 D4 (the version half) and 1165 D7;
- 1162 D6, its identity half and its release question.

## 03b: where the contracts live

Ruled 2026-12-01 (UTC): option B, amended to send `boot_ladder` and `grant_plan` to nife as well.

- All eleven contract crates fold into `nifeos/moho_abi` as modules, such as `moho_abi::clock`.
  Each module keeps its own `INTERFACE_ID` and `VERSION`. `moho_abi`'s own version keeps covering
  the kernel interface and `layout`.
- The contract crates' partsfoundry repositories retire.
- `boot_ladder` and `grant_plan` return to nife as crates that do not publish, and their
  repositories retire. `file_system_fixture` leaves as `nifeos/file_system_fixture`, which does
  not publish (nifeos/nife#5035).
- Narrowed 2026-12-07 (UTC): what other programs compile in from `grant_plan` (`rm_options` and
  `rm_report`) and from `file_system_fixture` (the `blank` layout and its interface identity and
  version) folds into `moho_abi` as modules. The planner stays in nife unpublished, and the
  fixture lives in `nifeos/file_system_fixture` unpublished. Milestone 756 (`process-tools`,
  `core-tools` and `disk-tools` leave first) holds the ruling.
- `subtree_scope`'s placement goes to its own review, milestone 1110
  (what an outside maintainer would fix in `subtree_scope`).
- Nothing here publishes on its own. The contracts publish only inside `moho_abi`, and that
  publish needs its own go.
- The fold waits until lanes have built 03a, 03c and 03e in each crate, so each module moves
  once. Archiving a retired repository needs the architect's go.

[The first-publish note](../../../notes/first-publish.md#contract-crates) states what this means
for publishing.

It settles these doors:
- 1158 D8, 1159 D9, 1161 D8 and 1161 D9;
- 1162 D9 and 1163 D9;
- the crates.io half of 1154 D8 and 1155 D7.

## 03c: the types of a contract's words, and the names that build them

Ruled 2026-12-01 (UTC): option A.

- A contract may define the values of a word: an operation, a state, a status, a flag set or a
  badge. Such a word is a `#[repr(transparent)]` struct over the wire integer. It has associated
  constants and `From<T> for u64`.
- It is a struct, not an enum, so an unknown value survives.
- Payload words, handles, slots and rights stay `u64`.
- An opcode is `Operation(u8)`.
- A call contract's builder is `request(operation: Operation, ..)`. A builder that cannot hold a
  value refuses it with a `Result`, and never masks it.
- Parameters follow [decision 0324](../../decisions/0324-the-names-of-message-and-result-words.md).
  One word is `word` or a name by meaning. Several words are `words: [u64; N]`. Results are a
  tuple.
- `byte_sink_contract`'s `first_word` and `word_zero` go to its names round.
- `OPERATION_SHIFT` is one `pub const` at each message contract's root. `clock_contract`'s moves
  out of `propose`. At the fold, `moho_abi` defines it once.
- The ruling ratifies `request`, `Operation` and `OPERATION_SHIFT`. Every other new name is
  provisional.

It settles these doors:
- 1156 D10;
- 1159 D8, the opcode half;
- 1160 D2;
- 1162 D6 (the entry-points half) and 1162 D10;
- 1164 D1, 1164 D2, and the parameter half of 1164 D8;
- 1165 D1, and 1165 D6 in part.

## 03d: refusal codes in a contract's replies

Ruled 2026-12-01 (UTC): option A.

- Every contract reply word that can carry a refusal carries a `Code` of
  [decision 0326 (the services' wire error code names and numbers)](../../decisions/0326-the-services-wire-error-code-names-and-numbers.md),
  decoded with `Code::from_word`.
- In every contract, `entropy_contract` included, an unknown operation answers
  `UnknownOperation` and a reserved bit answers `InvalidInput`.
- The terminal's `BAD_REQUEST` splits by cause. An unknown operation answers `UnknownOperation`,
  a reserved bit `InvalidInput`, and a badge that does not admit the operation
  `PermissionDenied`. The terminal's names round chooses the codes of its other three causes.
- `clock_contract`'s status 4 becomes a `Code`. Its own `REFUSED_` statuses stay values of its
  status field, since they are the protocol's outcomes, not refusals.
- These changes land in the same release that raises each `VERSION` from 0.1 to 1.0, so they
  need no second raise.
- It reverses, for the contract crates, the scope sentence of
  [decision 0327 (what a service answers for a verb it does not carry)](../../decisions/0327-what-a-service-answers-for-a-verb-it-does-not-carry.md).
  It overrides the range that 1165 D3 recommended.
- Where the `Code` table lives is a follow-up ruling, below.

It settles these doors:
- 1160 D4;
- 1165 D3, and 1165's ask for the refusal range;
- 1164's ask for one home for the reply error convention.

### Where the `Code` table lives

Ruled 2026-12-01 (UTC): option A, a follow-up to 03d.

- 0326's `Code` table lives in a module of `nifeos/moho_abi`, at a provisional path such as
  `moho_abi::service_error`. The module holds `Code`, `Code::from_word`, `Decoded`,
  `FIRST_SERVICE_CODE` and `LAST_SERVICE_CODE`.
- `Code` stays an enum apart from the kernel's `abi::Error`.
- No separate `service_error` crate exists.
- This reverses only 0326's placement in a leaf crate. Its table, its numbers and its decoder
  stand.
- A partsfoundry contract cannot depend on `moho_abi`, a nifeos crate, before the fold. So each
  contract's reply words take the `Code` as part of its fold into `moho_abi`.

## 03e: readers, reserved bits, mapped pages and constants-only contracts

Ruled 2026-12-01 (UTC): option A, all four parts.

- **Readers can fail.** A reader that can meet input it must refuse returns `Result<T, E>`, with
  `E` shaped by
  [decision 0329 (one error convention for the library crates)](../../decisions/0329-one-error-convention-for-the-library-crates.md).
  It is an associated function of the type it reads, such as `Message::decode` or `Roster::read`,
  or a `TryFrom`, and never a free function. The short name goes to the fallible reader.
- Pure field extractors stay free `const fn`. Predicates, accessors whose `None` has one cause,
  `ClockPage::read` and `CounterFrequencyPage::hertz` keep their form.
- The ruling ratifies `MessageWords` as a type name. Its field names go to `byte_sink_contract`'s
  names round.
- **Reserved bits.** A client sends a request, and the service refuses a set reserved bit, a byte
  past a message's count, or a count out of range.
- A service or a page writer sends growth slots: written zero, and ignored by readers. Defining a
  slot still raises the breaking part.
- A magic that matches in all but its version digits is a refusal of its own, apart from a
  foreign magic.
- **Mapped pages.** A page written before it is mapped has a safe reader over its bytes. Its
  `unsafe` constructor takes a `*const` pointer, never a `u64`. Where the contract fixes the
  address, the constructor takes no argument.
- The clock page has only the pointer constructor, since its writer runs while readers read.
- Each architecture's fixed address is a named constant on every target. The bare
  `PAGE_VIRTUAL_ADDRESS` exists only where the page is mapped. So `counter_frequency_contract`
  drops its aarch64 value, which repeats the x86_64 one.
- **A contract may carry no magic and no codec**, as `grant_contract` and `file_system_fixture`
  do.
- Every new name is provisional. The writer spellings go to the names rounds.

It settles these doors:
- 1157 D3 and D5; 1158 D5;
- 1159 D1, D3, D6 (as an associated `decode` on `Message`) and D7;
- 1160 D5; 1161 D1, D3, D5, and the reader half of D4;
- 1163 D2 and D4; 1164 D3;
- 1165 D5, and the reader half of D4.

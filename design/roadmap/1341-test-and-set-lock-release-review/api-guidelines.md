# The API Guidelines checklist

An appendix to [the milestone](../1341-test-and-set-lock-release-review.md). Each row gives a
verdict on one of the 54 items of the [Rust API Guidelines
checklist](https://rust-lang.github.io/api-guidelines/checklist.html) for
`partsfoundry/test_and_set_lock` at `c19be5a1`. A finding named in a row is the block's.

| code | verdict | why |
|---|---|---|
| C-CASE | met | `SpinLock`, `SpinLockGuard`, `test_and_set_lock`, `get_mut` and `into_inner` follow the case rules |
| C-CONV | met | `into_inner` consumes the lock and takes the `into_` prefix; `new` and `From<T>` construct |
| C-GETTER | met | the only `get_` name is `get_mut`, the standard library's spelling and meaning |
| C-ITER | not applicable | no collection type |
| C-ITER-TY | not applicable | no iterator type |
| C-FEATURE | not applicable | no Cargo features; `cfg(loom)` is a build condition |
| C-WORD-ORDER | met | `SpinLock`, `SpinLockGuard`, `try_lock` and `force_unlock` put the subject first |
| C-COMMON-TRAITS | met | `SpinLock` has `Debug`, `Default` and `From<T>`; the guard has `Debug` and `Display` |
| C-CONV-TRAITS | not applicable | no conversion between the crate's own types |
| C-COLLECT | not applicable | no collection |
| C-SERDE | not applicable | no serialized form |
| C-SEND-SYNC | met | `SpinLock<T: Send>` is `Sync`; the guard is `Send` when `T: Send` and `Sync` when `T: Send + Sync` |
| C-GOOD-ERR | not applicable | no error type; `try_lock` answers `Option` for its one cause |
| C-NUM-FMT | not applicable | no numeric type of its own |
| C-RW-VALUE | not applicable | no reader or writer over a caller buffer |
| C-EVOCATIVE | not applicable | no macro |
| C-MACRO-ATTR | not applicable | no macro |
| C-ANYWHERE | not applicable | no macro |
| C-MACRO-VIS | not applicable | no macro |
| C-MACRO-TY | not applicable | no macro |
| C-CRATE-DOC | not met | the crate page in `src/lib.md` gives no example (P1-2) |
| C-EXAMPLE | not met | only `SpinLock` has an example; the six methods and the guard have none (P1-2) |
| C-QUESTION-MARK | not met | the one example calls `other.join().unwrap()` (P1-2) |
| C-FAILURE | met | `try_lock` documents `None`, `force_unlock` has `# Safety`, and no public function panics |
| C-LINK | not met | `std::sync::Mutex` and `LockResult` are named without links (P1-2) |
| C-METADATA | not met | no `documentation` key and no `include` list; the package ships 44 files (P1-1) |
| C-RELNOTES | met | `CHANGELOG.md` has an `Unreleased` section with the first version |
| C-HIDDEN | met | the tests and loom models stay private; nothing is `doc(hidden)` |
| C-SMART-PTR | met | `SpinLockGuard` is a smart pointer and adds no inherent method |
| C-CONV-SPECIFIC | not applicable | no conversion between types |
| C-METHOD | met | `lock`, `try_lock`, `force_unlock` and `get_mut` take `&self` or `&mut self`; `into_inner` takes `self` |
| C-NO-OUT | met | no out-parameter |
| C-OVERLOAD | not applicable | no operator |
| C-DEREF | met | only the guard implements `Deref` and `DerefMut`; `SpinLock` does not |
| C-CTOR | met | `SpinLock::new` is `const` off loom, with `Default` and `From<T>` |
| C-INTERMEDIATE | not applicable | no multi-step computation with intermediate values |
| C-CALLER-CONTROL | met | the caller owns `T`, chooses `lock`, `try_lock` or `force_unlock`, and masks interrupts |
| C-GENERIC | met | `SpinLock<T: ?Sized>` accepts any `T`, and only the `Sync` impl adds `T: Send` |
| C-OBJECT | not applicable | no trait |
| C-NEWTYPE | met | `SpinLock` and `SpinLockGuard` are distinct types, and no raw flag reaches the caller |
| C-CUSTOM-TYPE | met | the guard is a custom type, and no public item takes a primitive flag or pointer |
| C-BITFLAG | not applicable | no public flag constant |
| C-BUILDER | not applicable | no type with optional parts |
| C-VALIDATE | met | `Sync` checks `T: Send` at compile time, and `force_unlock` states its unsafe contract |
| C-DTOR-FAIL | met | `SpinLockGuard::drop` stores Release and cannot panic |
| C-DTOR-BLOCK | met | `SpinLockGuard::drop` does not block or wait |
| C-DEBUG | met | `SpinLock` and `SpinLockGuard` implement `Debug`, and the guard `Display` |
| C-DEBUG-NONEMPTY | met | `SpinLock` prints `SpinLock { data: ... }` or `SpinLock { data: <locked> }` |
| C-SEALED | not applicable | no trait |
| C-STRUCT-PRIVATE | met | the fields of `SpinLock` and `SpinLockGuard` are private |
| C-NEWTYPE-HIDE | met | both types keep their fields private and expose no flag |
| C-STRUCT-BOUNDS | met | the structs carry only `?Sized`, which lets them hold unsized data |
| C-STABLE | met | no runtime dependency; `loom` 0.7 under `cfg(loom)` appears in no public item |
| C-PERMISSIVE | met | MIT OR Apache-2.0, with both texts at the crate root |

Totals: 28 met, 5 not met, 21 not applicable.

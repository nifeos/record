---
status: DECIDED
raised: 2026-11-26
decided: 2026-11-26
ratified_by: calef
---

# 329. One error convention for the library crates

The survey read each crate's `origin/main` on 2026-11-26 (UTC) and the record at `b687ebaaab`. [`costs.md`](0329-one-error-convention-for-the-library-crates/costs.md) has the per-crate counts.

## The convention

Ruled 2026-11-26 (UTC): option A, the convention below, for every library crate; each crate's release review gets a finding that follows it. Write the implementations by hand: a derive crate such as `thiserror` needs its own dependency ruling, and a crate can adopt one later without touching its interface.

1. A refusal is a `Result<_, E>`, where `E` is a type of the crate: never `()`, `bool`, a bare `T`
   or a raw integer. `Option` answers only an absence with one cause, such as a lookup that finds
   nothing or an iterator's end (block 1111's decision 3 stands). A public function panics only on
   a precondition the caller can check first, stated under `# Panics`, such as a `const fn`
   assertion that fails at compile time; what the input or the device decides is a refusal.
2. Every public error type implements `Debug`, `Display` and `core::error::Error`, which is stable
   in `core` since Rust 1.81; every crate declares 1.85 or later.
3. A message describes its own level only, in lower case with no closing period. An error that wraps
   another returns it from `source` and leaves it out of `Display`.
4. Every public error enum is `#[non_exhaustive]`, and so is each variant with named fields. A unit
   variant and a tuple variant that holds one wrapped error stay unmarked, so a caller can still
   build and match them. An error struct keeps its fields private or carries the attribute. An enum
   that another crate numbers one to one stays exhaustive, so a new variant breaks that crate's
   build: `domain_name_system::ReplyError` keeps block 1136's door 2.
5. Each cause has its own variant, and named fields hold its data. A tuple variant holds one wrapped error and nothing else. A
   variant that holds a wrapped error beside other data names that field `source`.
6. A parser that walks a variable-length structure reports the byte offset of each refusal that
   has one. When every refusal has a position, the error is a struct with a private `offset` and a
   `kind()` enum, as `Utf8Error`, `nom` and `dtoolkit` carry location outside the kind. When some
   have none, each variant with a position gets a field named `offset`.
7. A call that takes ownership of a value and refuses it hands the value back through `into_inner`,
   the name of the stable `PoisonError::into_inner`.
8. Entry points share an error enum when their sets of variants overlap; an enum splits when its
   entry points fall into groups that share no variant. Each fallible function's `# Errors` section
   lists the variants it returns.
9. Every error type derives `Clone`, `PartialEq` and `Eq`, and `Copy` unless it holds a refused
   value. A type that holds a refused `T` implements `Debug`, `Display` and `Error` for every `T`
   without printing it, as `PoisonError<T>` does, and is `Send` and `Sync` exactly when `T` is. A
   type generic over a device error `E` is an `Error` when `E` is one.
10. An error type's name ends in `Error`, in the verb-object-error order of the API Guidelines'
    C-WORD-ORDER. A crate or module with one family names it `Error`, as three modules each of
    `e1000e` and `designware_ethernet` do. A type for a bad value names the value, as
    `StationMacAddressError` and `Utf8Error` do. The object is left out where the module makes it
    plain, as `StartError` does. A variant does not take the ending, as
    `ApplySpeedError::UnsupportedLink` does. Ruled 2026-12-25 (UTC).

## Why these rules

Rules 4 to 10 become one-way doors at publish: a crate can drop `#[non_exhaustive]` or add a derive later without breaking anyone, and cannot do the reverse. On a close call the stricter rule wins.

- Rule 3: `source` keeps the cause out of the message, so a chain printer shows each level once. The standard library's `Error` documentation allows either form, never both.
- Rule 4: an unmarked variant cannot gain a field later, and the reviews keep asking for more data in variants.
- Rule 5: `thiserror` reads the same `source` field and single wrapped error, so a crate can switch to it later without changing a public item.
- Rule 7: `heapless` returns a bare `T`, which cannot implement `Error`, and `arrayvec` keeps the value private behind a method.
- Rule 8: an enum shared by entry points with no variant in common shows a caller causes its call cannot return.
- Rule 10: a caller finds the error type by its name; C-WORD-ORDER puts the object before `Error`.

## What each option lost on

- A2 marks enums and structs but no variants, saving 40 test rewrites; it loses because an unmarked variant cannot gain a field later.
- B (the traits only, rules 1 to 3) leaves each crate's one-way shape to its own review; a trait can arrive after publish in a minor release, and a shape cannot.
- C adds a shared `ErrorKind` crate and a `kind()` to every error; the crates share no failure vocabulary (a FAT cluster chain and a refused shell option share only `Other`), and it binds crates that stand alone.
- D merges each crate's entry points into one enum, putting families that share no variant in one type, against rule 8.

## Example

```rust
// device_tree_blob today
#[non_exhaustive]
pub enum Error { BadMagic(u32), BadToken(u32), Truncated, /* seven more */ }

// under A: every refusal has a position, so rule 6's struct shape
#[non_exhaustive]
pub struct Error { kind: ErrorKind, offset: usize } // with kind() and offset()

#[non_exhaustive]
pub enum ErrorKind {
    #[non_exhaustive]
    BadMagic { found: u32 },
    #[non_exhaustive]
    BadToken { token: u32 },
    Truncated,
    /* seven more */
}
```

The fields `offset` and `source`, the methods `into_inner` and `kind`, each new type and each rename stay provisional until a crate's review ratifies them.

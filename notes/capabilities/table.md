# The capability table crate: `capability_table`

An appendix to `nifeos/nife:notes/capabilities.md`, which says what a capability is and
why the kernel has no `open()`. This page carries the design of the crate that holds the table, the
rights and the two pure decisions the kernel makes about supervision. The rulings it implements are
§10 (process model: capability-based, microkernel), §12 (Call/Reply IPC: a one-shot reply
capability), §16 (object revocation: reclaim the objects a process built) and §32 (a supervisor may
collect a corpse without being able to build one).

## The table

The table is flat: an array of slots, each holding an object and its rights. seL4 uses a tree of
CNodes with guard bits, which buys sparse capability spaces and costs a great deal of explanation.
A flat array is an fd table with a type tag on each entry, which is what a capability space is. A
sparse version, if one is ever needed, is a change to that one file.

The unforgeability is an array and two checks: the bound and the slot's generation. The table lives
in kernel memory and userspace sees only a key, a slot number with that slot's generation. A key
names nothing outside its holder's table, so a process cannot fabricate slot 7 for the reason it
cannot fabricate fd 7.
There is no cryptography. A brand-new table holds nothing, so a fresh process can name nothing until
somebody hands it something. Under Unix a fresh process inherits every fd its parent had.

An empty slot answers `NoSuchSlot`, and a key whose capability was removed answers `StaleKey`, which
the kernel reports as `NoSuchSlot`. Both hold even when the caller asked for rights. "You may not"
and "there is nothing there" are different answers, and the second leaks less.

The table is a const-generic array, so its size is part of its type and creating one touches no
heap. The kernel picks the size once, in `kernel/src/capability_object.rs`; tests and proofs pick small ones.

## Rights only narrow

The one operation on the delegation path is intersection. `Capability::delegate` holds the rule
once: the source must hold `GRANT`, and the crate refuses a request for rights the source lacks
instead of clamping it. A loader that quietly grants less than was asked is a loader nobody can
reason about. `CapabilityTable::derive` and the kernel's `Delegation::derive` both call `delegate`,
so the proof `delegation_needs_grant_and_never_widens` covers the code the kernel runs. If delegation
could widen authority, anyone could hand themselves the rights they were denied by passing a capability to themselves.

- `GRANT` is the right to pass a capability on. It makes delegation a decision rather than an
  accident. Unix has no equivalent, which is why a child inherits every fd by default and
  `FD_CLOEXEC` had to be added afterward.
- `ENUMERATE` is the right to learn what exists, the kernel twin of the filesystem's directory
  `ENUMERATE`. Listing is a larger power than reading something you were handed. It exists for
  milestone 126 (the `procps` package): `SURVEY` first needed `READ`, and `READ` on a supervision
  rendezvous is also what `RECEIVE` and `REAP` take. The ruling of 2026-08-17 was that a domain
  names its members and never acts on them, and one bit for three operations cannot express that.
  Only `Rendezvous` consults it. `AddressSpace` would want it for `pmap` and `MemoryRegion` for
  `free`, and both wait for a consumer that can say what it needs.
- `BIND` is the right to add a thread to a process, from milestone 812 (`std::thread::spawn` runs
  real threads in one address space) and §269 (how threads share a process) fork 1. Adding a thread
  is running code inside the process, so it is an authority that can be withheld and narrowed.
  Zircon's `ZX_RIGHT_MANAGE_THREAD` is the same shape.
- `ALL` is every defined bit, and `from_bits_truncate` masks against it. A right missing from `ALL` is
  dropped at every delegation, so a new constant must widen the mask.

## Minting outside `derive`

`MemoryRegion::SPLIT` mints a child budget's capability without going through `derive`, so the
proof that `derive` never widens rights does not reach it. `MemoryRegion::RETYPE` and every
`RETYPE_OBJECT` arm mint the same way, from milestone 824 (a retype mints no right its budget lacks).
All of them go through `Capability::mint_child`, which takes no rights argument and copies the parent's.
`split_never_widens_rights` proves the child's rights equal the parent's, which implies the subset
relation the rest of the model is stated in.

Equality is the precise claim because of §16's amendment, which has `SPLIT` pass `GRANT` down only
when the parent holds it, so delegability comes from the root's mint. `memory_region_root_capability` mints
once with `Rights::ALL`, `SPLIT` inherits, and `CAPABILITY_INSERT` narrows on the way into a child. Rights
down a budget tree never increase, and a spend-only (`GRANT`-less) budget cannot split itself a
`GRANT`-bearing child.

## Reap and survey

`reap_decision`, in `kernel/src/sched/region_reaping.rs`, is the whole authorization of
`rendezvous::REAP`, as pure logic `sched::reap_supervised` calls before it reclaims. It and
`survey_includes` live in the kernel rather than in `capability_table`, because they speak of
supervision and rendezvous, which are the kernel's, and the table crate does not. It takes no `Capability` and returns none, so a supervisor
gains no authority by reaping. The supervision check comes first, so a live stranger and a stale
name give the same answer. Only inside the relationship does liveness change the answer.

`survey_includes` scopes `rendezvous::SURVEY` (`sched::survey_supervised`) with the same predicate.
The threads a supervisor may see are the threads whose deaths arrive on its rendezvous, so the view
cannot drift from the relationship. Liveness is not an input, so `ps` shows a dead child not yet
collected. The proof runs both ways: a stranger is never shown, and every member is, so a missing
entry means the thread is gone rather than hidden.

## Two doors, and the counts they keep

Besides the slots, a table records which are free, how many are occupied and the most that ever
were. Each is a second record of what the array says, worth having only if it cannot drift. So the
fields are private to one module, which changes a slot only through `fill` and `empty`. Every
mutator outside it (`insert`, `insert_at`, `insert_at_or_above`, `remove`, `remove_matching`) is written
in terms of those two, so a new one cannot forget the bookkeeping: the compiler refuses the field
access. That is rung one of the ladder in `AGENTS.md`.

The free-slot set has bit `i` set when slot `i` is empty. Set-means-free makes `insert`'s first
free slot one `trailing_zeros` in the first nonzero word, and keeps bits at and above the capacity clear, so a
full table is all zero words. It replaced a linear scan that LLVM unrolled once per slot, which grew
the IPC fastpath with every slot (`script/fastpath-footprint`). The set is four `u64` words, so a
table holds at most `MAXIMUM_SLOTS`, 256, and a larger one does not build. A second set of that size
marks the retired slots. nife's table has 64 slots (milestone 754 (the capability table grows to 64
slots)) and is 2,632 bytes, with a generation counter per slot. Before it grows,
`design/roadmap/0778-capability-tables-sized-per-process.md` is the question to answer.

`remove_matching`, the revocation sweeps' primitive, walks the occupied mask rather than `0..N`. A
sweep runs over every thread's table for every frame a revocation touches, so its cost belongs on
what a table holds, not its capacity. It reads each slot once rather than a `get` and `remove` pair.

`len` reads `used`, which is kept by the doors rather than counted on demand, and `peak_occupied_slots` reads the largest
`used` ever held, for that table. It never falls: a mark that dropped when the table drained would
report what a table is holding, not what it reached. The crate keeps no process-wide state. The
kernel keeps the highest figure over every thread's table in one global, `HIGHEST_LEN`
(`kernel/src/capability_object.rs`). It lets the idle loop see that the mark moved without walking
256 thread tables under the scheduler lock. The kernel's `CapabilityTable` wraps the crate's, and its
three inserts are the only way in, so no insert can leave the global behind. The global does not say
which thread's table set it.

Each insert pays two loads and a compare for this: `call_reply` costs 0.38% more on aarch64 and 2.1%
more on riscv64 than with the crate's own global, and `ipc_rtt` costs the same. The cost is accepted
provisionally (nifeos/nife#4480). Two later options would remove it: fold a dying table's figure into
the global at thread death and walk the live tables when the line prints, or a hook in the crate on
table growth.

## The proofs

The Kani harnesses quantify over every input: `derive_never_widens_rights` and
`delegation_needs_grant_and_never_widens` cover all 2^31 source and requested rights at once. They run under `cargo kani` (`script/verify`), not `cargo test`.

The table harnesses build a table in storage of 67 slots, so a table may cross from the first
free-slot word into the second, at slot 64. Most bound its size by the storage, as an assumption.
Three consecutive slots, from slot 0 or from slot 62, hold arbitrary state; every other slot is
empty at generation zero. A claim over every slot is checked at one symbolic position, which keeps
each loop short. The harnesses that search for a free slot carry `#[kani::unwind(5)]`: the search
visits the four words of the free-slot set. A loop that ran longer would fail the unwinding
assertion: a verification failure, not a quietly weaker proof.

`derive_never_widens_rights` states its claim in raw bits, `x & !y == 0`, rather than through
`is_subset`. `derive` guards on `is_subset`, so a consistently wrong predicate would satisfy a
claim phrased through it; swapping its operands left such a phrasing green.
`a_removed_capability_stays_removed` checks the storage before the accessors, so the claim rests on
the array rather than on two readers of it.

*Name: provisional, minted 2026-10-24 (UTC) by lane comments/929-crates-12, after the thing it
describes. calef names files.*

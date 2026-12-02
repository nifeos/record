# How others hand a running program more memory

An appendix of [milestone 851 (a running program acquires more memory as it needs
it)](../0851-a-running-program-acquires-more-memory.md). A lane read the OpenBSD and FreeBSD
entries in their sources on 2026-12-02 (UTC): OpenBSD's at the revisions named here or in the
milestone, FreeBSD's in freebsd-src at `d419e4933f7c`. The rest come from memory, unchecked, and
the building lane owes a read of each.

The BSDs first:

- OpenBSD malloc(3): an allocation over half a page gets its own mapping and goes back to the
  system at `free`, less a bounded cache (`lib/libc/stdlib/malloc.c` rev 1.303). Fork 3's large
  allocations, at a higher threshold.
- OpenBSD limits: `RLIMIT_DATA` bounds a process's data size, and `mmap` refuses a mapping that
  would pass it (`sys/uvm/uvm_mmap.c` rev 1.204). Memory alone limits a program, as in fork 7.
- OpenBSD uvm: backs anonymous memory on first touch. A fault with no free page waits for the
  pagedaemon; once swap is full, the trap handler kills the faulting process. It chooses no victim.
  Fork 4 C.
- FreeBSD: overcommit by default, and a page-daemon OOM killer of last resort, `vm_pageout_oom`,
  that kills the process whose address space would free the most pages (`sys/vm/vm_pageout.c`).
  Fork 4 C.
- FreeBSD's libc malloc (jemalloc, `contrib/jemalloc/src/pages.c` and `pac.c`): free pages inside
  the heap go back by `madvise` after a decay delay (`dirty_decay_ms`). nife cannot do that below a region, which is why fork 3 separates large allocations at
  all.

Then the others:

- seL4: the kernel allocates nothing, and a memory server hands out untyped. Fork 1 A's shape.
- Genode: a child out of RAM quota asks its parent, which may upgrade it. Fork 1 B.
- Windows: `VirtualAlloc` reserves, then commits against a system commit limit. No overcommit and no
  OOM killer: a commit past the limit fails. Fork 4's reserve and commit.
- KeyKOS, EROS and Coyotos: space banks, hierarchical capabilities to allocate storage with limits.
  Destroying a bank reclaims all allocated from it. The closest ancestor of forks 1 and 5.
- Fuchsia Zircon: VMARs reserve and VMOs back, like reserve and commit. Jobs form a tree with
  memory limits, yet it added pressure signals and a component-level killer.
- seL4 with CAmkES: each component's memory is fixed at build time, like fork 6's boot servers.
- Pressure notices, for milestone 850's "please shrink" signal: Android `onTrimMemory`, iOS
  `didReceiveMemoryWarning`, Windows memory resource notifications.

# P2: may follow

An appendix to [the milestone](../1336-page-frames-release-review.md).

## P2-1. A 0.x dependency appears in every signature

Verified in source (C-STABLE).
`PhysicalMemoryAddress` comes from `memory_address_kinds` 0.1.0-pre.1, which is a git tag and not on crates.io. It appears in `PageFrame`, `PageFrameAllocator::new`, `mark_free`, `mark_used` and the frame constructors. A breaking release of that dependency changes this crate's public interface. Rule 3 of the 1.0.0 section of [the first-publish note](../../../notes/first-publish.md#from-0x-to-100) holds it for the 1.0 release. Change: none before 0.1.0; revisit when `memory_address_kinds` reaches 1.0. Door: two-way until the 1.0 rule applies. Effort: S.

## P2-2. Allocation takes no placement or upper bound

Verified in source.
`alloc_contiguous` and `alloc_contiguous_aligned` search from frame 0 and return the first fit. A caller with a 32-bit direct memory access mask or a reserved range cannot restrict a request in one call. `bitmap-allocator` 0.4.6 takes an optional base in `alloc_contiguous`, `free-list` 0.3.4 offers `allocate_outside_of` and `allocate_with`, `buddy_system_allocator` 0.13.0 offers `alloc_at`, and `frame-alloc` 0.1.0 offers `alloc_in_region` and `alloc_in_chain`. A caller can create a second `PageFrameAllocator` over the lower span today, at the cost of a second bitmap and separate bookkeeping. Change: an additive entry point that takes a range or an upper bound, with a provisional name for the names round, after 0.1.0. Door: two-way, an addition. Effort: M.

## P2-3. No iterator over free frames or runs

Verified in source (C-ITER, C-ITER-TY).
The crate exposes `is_used` for one frame, `Stats` for counts and `largest_free_run` for one length. It exposes no iterator over free frames or free runs. `bitmap-allocator` 0.4.6 has `next(key)` over free bits, and `free-list` 0.3.4 has `iter()` over free `PageRange`s. A caller that reports fragmentation scans every frame through `is_used`. Change: an iterator over free frames or free runs with a named type, after 0.1.0, with a provisional name for the names round. Door: two-way, an addition. Effort: S.

## P2-4. Contiguous allocation scans from frame 0 each call

Verified by the benchmark in the block.
`alloc_contiguous` and `alloc_contiguous_aligned` start their scan at frame 0 on every call. Over 4,096 runs of eight frames from 65,536, `alloc_contiguous` takes 43,534.6 ns per run. The leading comparator `buddy_system_allocator` 0.13.0 takes 109.3 ns, `bitmap-allocator` 0.4.6 takes 299.8 ns, and `free-list` 0.3.4 takes 34.7 ns. The crate's own documentation says the scan hint that `alloc` advances stays where it was. Change: keep a private contiguous scan hint that starts at the last returned run and wraps, and reset it in `mark_free` and `free`; update the Kani harnesses' struct literals for the new field. Door: two-way, because no public item changes. Effort: S.

## P2-5. The proof surface has gaps

Verified in source and the README.
The aligned-run harness covers alignments of 1, 2, 4 and 8 frames at the fixed base `0x4000_1000`, and it excludes the 16-frame `GICv3` pending table that the method's own documentation names. No harness covers `free_contiguous`, `new`, `largest_free_run` or the panics in `free` and `free_contiguous`; the README states all of this. partsfoundry/page_frames#7 closed after the documentation stated the bound, and the host tests cover the unproven functions. Change: widen the aligned harness to a 32-frame bitmap that reaches a 16-frame alignment and an arbitrary aligned base, and add harnesses for `free_contiguous`, `new` and `largest_free_run`, each with a falsification patch. Door: two-way, an addition. Effort: M.

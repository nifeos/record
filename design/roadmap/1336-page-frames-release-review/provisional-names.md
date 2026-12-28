# 1336 appendix: the names

An appendix to [the milestone](../1336-page-frames-release-review.md). It lists the names this review adds or reopens.

The names that the 2026-11-20 (UTC) ruling ratified stand, including `PageFrame`, `PageFrameAllocator`, `FRAME_BYTES`, `Stats`, `page_frames_in`, `page_frames_covering`, `largest_free_run`, `free`, `is_used` and the frame constructors, except `alloc` and `alloc_contiguous`, which [the ruling of 2026-12-27 (UTC)](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339) renames to `allocate` and `allocate_contiguous`. The naming rule of 2026-12-09 (UTC) makes the parameter `bytes` of `mark_free` and `mark_used` `size_bytes`.

D1 and D4 are ruled 2026-12-27 (UTC) in [the ruling comment](https://github.com/partsfoundry/page_frames/pull/21#issuecomment-8127450339). The names under their ruled spellings are ratified:

- `bitmap_size_bytes`, `allocate_contiguous_aligned` and `free_contiguous`, as the review recommended.
- `PhysicalAddressError`, the error type of P0-2.
- `AllocateError`, the error enum of P0-3, with the variants `OutOfMemory`, `ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo` and `AlignmentOverflow`.
- `Stats::frames` and `Stats::used_frames` as const accessors over private fields. [The review package](../../../notes/crate-reviews/page-frames.md#names) ratifies both spellings as fields, so only their use as an accessor is new.

Only the P2 additions' names stay provisional:

- P2-2: a placement or upper-bound entry point on `PageFrameAllocator`.
- P2-3: an iterator type over free frames or free runs.

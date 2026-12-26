# 1336 appendix: the names

An appendix to [the milestone](../1336-page-frames-release-review.md). It lists the names this review adds or reopens, all provisional for the names round of D4.

The names that the 2026-11-20 (UTC) ruling ratified stand, including `PageFrame`, `PageFrameAllocator`, `FRAME_BYTES`, `Stats`, `page_frames_in`, `page_frames_covering`, `alloc`, `alloc_contiguous`, `largest_free_run`, `free`, `is_used` and the frame constructors. The naming rule of 2026-12-09 (UTC) reopens one parameter: `bytes` of `mark_free` and `mark_used` becomes `size_bytes`.

Three built public names remain provisional, and D4 asks the round to keep them:

- `bitmap_size_bytes`.
- `alloc_contiguous_aligned`.
- `free_contiguous`.

The review adds these provisional names:

- `AlignmentError`, the error type of P0-2.
- `AllocError`, the error enum of P0-3, with the variants `OutOfMemory`, `ZeroFrames`, `RequestTooLarge`, `AlignmentNotPowerOfTwo` and `AlignmentOverflow`.
- `Stats::frames` and `Stats::used_frames` as const accessors. [The review package](../../../notes/crate-reviews/page-frames.md#names) ratifies both spellings as fields, so only their use as an accessor is new (P0-1's recommended A).

The P2 additions carry provisional names for the same round:

- P2-2: a placement or upper-bound entry point on `PageFrameAllocator`.
- P2-3: an iterator type over free frames or free runs.

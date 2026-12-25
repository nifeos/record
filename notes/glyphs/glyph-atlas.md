# The glyph atlas

An appendix to [notes/glyphs.md](../glyphs.md), which says how the terminal uses its font.
The design of the terminal's font, its coverage tables, and the reason its blend is in linear light
are in [docs/glyph-atlas.md](https://github.com/partsfoundry/glyph_atlas/blob/main/docs/glyph-atlas.md)
of [partsfoundry/glyph_atlas](https://github.com/partsfoundry/glyph_atlas), and the provenance of
DejaVu Sans Mono is in [docs/dejavu.md](https://github.com/partsfoundry/glyph_atlas/blob/main/docs/dejavu.md).

In nife, `crates/video_terminal` and `xtask` take `glyph_atlas` as a pinned git dependency. The
[determinism appendix](../../design/roadmap/0142-a-text-display-worth-living-in/determinism.md) of
milestone 142 (a text display good enough that people use it instead of a GUI) holds the
measurements behind the tables.

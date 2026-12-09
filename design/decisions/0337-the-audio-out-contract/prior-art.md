# Prior art for §337, read 2026-12-09

The sources behind [§337 (the audio-out contract)](../0337-the-audio-out-contract.md). The main page
is complete without it. Each line says READ (a fetched source) or RECALLED (memory, unconfirmed).
OpenBSD is the model, as the prior-art rule asks, because it has the cleanest split between a
hardware driver and everything above it. FreeBSD shows the other design. Linux is a cross-check
only. The research pass fetched each source and I re-read none of them.

## OpenBSD

- READ, `audio(4)`, `sio_open(3)`, `sndiod(8)` and `sys/dev/audio.c` (ISC). The client fills a
  parameter structure (bits, signedness, byte order, rate, channels, a buffer size), asks, then
  reads back what the service actually set, and converts itself or fails. A rate within about
  0.5 percent "should be ignored". `sio_getcap` exists and the page calls it not recommended,
  because no exhaustive list exists. Parameters cannot change after start.
- READ, `audio_hw_if.set_params` (`audio_if.h`, a four-clause BSD license, so followed for ideas
  only): the hardware driver sees one fixed format, may round it, and the layer above reads it
  back. The kernel converts only mu-law and A-law, never rate or channels.
- READ: playback buffers are at most 64 KiB, at least two blocks, a block at least 1 ms. A late
  writer gets silence and `AUDIO_GETPOS` counts the bytes inserted. Playback starts when the buffer
  fills. `sndiod` mixes every client and defaults to 48 kHz and 160 ms.
- READ, commit `1cf2860827` in the openbsd/src mirror, 2015-06-25 ("Reimplement the audio driver
  in a simpler way, removing unused/unusable functionality"): `sys/sys/conf.h` 1.133 sets the audio
  device's mmap entry to `enodev`, and the audio device has had no mmap since. Commit `7cb42e31c8`
  (2016-09-14) removed `mappage()` from the hardware interface, and commit `18b10ac72a`
  (2022-10-18) removed the unused `AUDIO_PROP_MMAP`. Today's `audio(4)` offers `read()`, `write()`
  and `AUDIO_GETPOS`, and no mmap.
- Settles: the client proposes, the service answers with the truth, and a mixer sits above a driver
  that serves one fixed format. Underrun is silence plus a counter. Samples move by `write()` and
  the position by a query, which is the shape the first fork of §337 (the audio-out contract) took.

## FreeBSD and NetBSD

- READ, `sound(4)` and `sys/dev/sound/pcm` (BSD-2-Clause): virtual channels convert every playback
  stream to one mixing format before mixing, in the kernel. `hw.snd.latency` is one knob from 0 to
  10. Starting a channel fills its buffer with silence.
- RECALLED: NetBSD's `audio(4)` is the origin of OpenBSD's hardware interface, and NetBSD later
  added in-kernel mixing that OpenBSD declined.
- Settles: kernel conversion and mixing work, and are the design this contract does not copy. One
  latency knob is worth having.

## Fuchsia

- READ, `fuchsia.hardware.audio` (`ring_buffer.fidl`, `stream_config.fidl`, `pcm_format.fidl`) and
  `audio_core` (Fuchsia's BSD-style license): the driver advertises supported formats (channel
  sets, sample formats, bytes and valid bits, rates). `GetVmo(min_frames, ...)` returns a shared
  ring at least `min_frames` plus the driver's transfer size. `Start` returns a start time, and
  position then advances at the sample rate. A hanging `WatchClockRecoveryPositionInfo` returns a
  timestamp and a position. Past the write point, "audio presentation is undefined". `audio_core`
  mixes in userspace, and its output stage writes silence when it underflows.
- Settles: an advertised list is the shape a later capability query can take, since fork 1 ruled
  for OpenBSD's propose and read back. The shared ring and the position the client reads without a
  message are prior art for option A, which §337 (the audio-out contract) refuses for now. This contract drops the clock-recovery and delay watches for a first version and
  defines the late case as silence rather than undefined.

## Genode, Redox, Plan 9

- READ, Genode `audio_out_session.h` (AGPL-3, read for ideas only): a fixed 44.1 kHz float stream,
  one channel per session, 512 frames per packet, a 256-packet queue, a position pointer the server
  updates, and signals both ways. The shared queue and position are prior art for option A.
- READ, Redox `audiod` (MIT repository, no per-file notice): one fixed format (signed 16-bit
  stereo), a 2,048-sample queue per client, a write to a full queue returns would-block, a mixer
  sums the handles and writes 512-sample blocks to the hardware scheme.
- READ, Plan 9 `audio(3)`: one default format and a status line reporting buffered bytes.
- Settles: the minimum working contract is one format, a way to say "full" or a position, and a
  separate mixer. A 512-frame block (10.7 ms at 48 kHz) is common to Genode and Redox.

## Linux (cross-check only)

- READ, `asound.h` and `writing-an-alsa-driver.rst` (GPL): `hw_params`, prepare, start, drop, delay
  and a position sync, and an xrun state. The access modes offer mmap (`SNDRV_PCM_ACCESS_MMAP_*`)
  beside read and write (`SNDRV_PCM_ACCESS_RW_*`). The mmap modes are prior art for option A. A driver that reports an xrun stops the stream and the
  client prepares it again. PipeWire's defaults are 48 kHz and a 1,024-frame quantum, 21.3 ms.
- RECALLED: negotiation is by masks and intervals, and `dmix` mixes on the client side.
- Settles: stopping on underrun is the opposite choice to the BSD one. Fork 2 chose silence.

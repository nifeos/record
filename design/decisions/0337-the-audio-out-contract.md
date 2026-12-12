---
status: DECIDED
raised: 2026-12-09
decided: 2026-12-10
ratified_by: calef
---

# 337. The audio-out contract

*The merge queue mints this section's number; 337 holds the place until then. Every name below is
provisional.*

Milestone 1172 (audio on radon: a tone out of the 3.5 mm jack, then I2S) needs two programs to
agree on how sound crosses between them. One is a driver that owns an audio device. The other
has samples to play. nife has no such agreement. Such an agreement is code that both sides
import (§311 (a contract between programs is code, not prose)). Its form is an architect's call,
because every later audio program will follow it. The hardware it must fit is in
[`radon-audio-path.md`](0337-the-audio-out-contract/radon-audio-path.md), and the prior art is in
[`prior-art.md`](0337-the-audio-out-contract/prior-art.md).

## Fork 0, the transport, ruled

Ruled 2026-12-09 (UTC), option B of fork 0: one message per chunk of samples. The
rules in force:

- A client sends `WRITE` with its samples in a transfer region, as the block servers do. The driver
  copies them into its own DMA ring, which it loops, and replies when the ring has room. A full ring
  holds the reply back, and that is the flow control.
- If the client is late, the driver plays silence and counts the frames it substituted. The stream
  goes on. That is OpenBSD's rule.
- The client and the driver share no ring and no position page. The position is a query
  message, like OpenBSD's `AUDIO_GETPOS`, and it reports the frames played and the frames of
  silence inserted.

The reasons:

- OpenBSD, the strongest BSD here, plays through `write()`. Its 2015 rewrite of the audio driver
  took mmap away from the audio device ([`prior-art.md`](0337-the-audio-out-contract/prior-art.md)
  names the commit).
- A late client stalls the driver under neither option. The driver keeps its own DMA ring looping
  and plays silence when it runs dry, and a server that only answers calls never waits on a client.
- What a shared ring would save is one copy of 190 KiB a second and a round trip for the position.
  Neither is measurable at these rates.
- A shared ring would put a page shared between a client and a driver that holds DMA on a board
  with no IOMMU (the JH7110). That is one more untrusted input, and its layout becomes a published
  format.
- B is the stricter door. A later version can add a shared-ring mode as a new operation, but
  nobody can take a shared ring away once programs use it.

Forks 1 to 4 below have rulings too, and forks 5 to 7 carry provisional answers to two-way doors.

## Background

Digital audio is a stream of samples. A sample is one number, the loudness of one channel at one
instant. A stereo stream at 48,000 frames a second, 16 bits a sample, is 192,000 bytes a second, or
about 190 KiB. That is a small amount of data. The hard part is time: the converter that turns
numbers into voltage consumes one frame every 20.8 microseconds whether or not the next one has
arrived. If the program that produces the samples is late, the listener hears a gap or a buzz. So an
audio contract is mostly about who keeps the converter fed and what happens when they cannot.

In nife the shape is already known (§10 (process model: capability-based, microkernel)). A driver
runs in its own process, holds the device and its direct memory access (DMA) region, and serves
clients through an endpoint. Control goes by message and bulk data by shared frames. The block
servers do it with a transfer region, and the framebuffer driver does it with a surface that
client and driver both map (§29 (the framebuffer is a bigger grant, not an exemption)). A device
that needs more memory gets a bigger grant, and the client never learns a physical address.

Two facts about radon, the one board this milestone targets, shape the choice. The appendix
holds both. The pulse-width-modulation digital-to-analog converter (PWMDAC) that drives the jack has
no interrupt line, and nothing read says its input queue holds more than a couple of samples. So
a processor that feeds it one sample at a time must keep a 20.8 microsecond pace, and no service
can promise that. The chip's AXI DMA engine can feed it from memory instead and raises one
interrupt per finished block. The JH7110 also has no IOMMU, so the program that programs that engine can
reach all of memory (the appendix and `notes/dma.md` give the rule). That program is the audio
driver, never a client.

## The contract the ruling sets

The driver holds the DMA ring inside its own DMA region, and no client maps it. The AXI DMA engine
reads the ring in a loop of a few descriptors that never change after `START`. At each block
boundary the driver clears the block just played, so a block nobody refilled plays as silence and
adds its frames to the silence count. A client shares only a transfer region with the driver,
which holds sample bytes and nothing the driver parses. The driver copies at most the frame count
the message names, clamped to the region, and treats the bytes as data.

Each verb is a `CALL` with a reply of a word or two. Errors follow §325 (the error vocabulary the
services speak on the wire), and operation 0 stays the version query:

- `OPEN(format, buffer frames, block frames)`: propose a format (fork 1) and a buffer and block
  size (fork 3). The reply carries the format actually set, the real rate included, and the ring
  and block sizes the driver set.
- `WRITE(frames)`: the samples are in the transfer region. The reply comes when they are in the
  ring, which is when a block frees to make room for them.
- `POSITION`: the reply carries the frames played and the frames of silence inserted since
  `START`. Both only grow.
- `START` and `STOP`. `START` zeroes both counts and begins the loop. `STOP` finishes the current
  block and halts.
- `CLOSE`.

A device that fails is answered `InputOutputError`, from §325 (the error vocabulary the services
speak on the wire). Ruled 2026-12-13 (UTC): the code means the device failed, for example the DMA
engine never went idle after a halt, or a `WRITE` was stranded because nothing would wake the
driver to finish it. The stream is over, and the holder may reopen it with `CLOSE` and then
`OPEN`. It is the one failure the contract names, beside the refusals of a request the driver
cannot serve.

A client sleeps in its `WRITE` until the ring has room, so it needs no notification and no
doorbell. A video program that lines its frames up with the sound asks `POSITION` when it needs
the answer, and pays one round trip.

## Option A, recorded and refused for now

The driver and its client would share two things. The first is the ring itself, inside the
driver's DMA region, mapped read-write into both. The client writes samples ahead of the
converter, and the DMA engine reads them in a loop. The second is a position page, mapped into
both, with three 64-bit counters that only grow, each written by one side: `written` by the
client, and `played` and `underruns` by the driver. The client reads its position from the page
with no message, and waits on a notification the driver signals at each block boundary (§101
(notification objects: async multiplexing without wait-any)).

Fuchsia's audio drivers work this way (`GetVmo` returns a shared ring, and a client reads its
position instead of asking). Genode's audio session shares a position the server updates, and ALSA
offers an mmap mode beside `write()`. [`prior-art.md`](0337-the-audio-out-contract/prior-art.md)
marks each as prior art for A.

Refused for now, for the reasons under the ruling. The copy and the round trip it saves are not
measurable at these rates. The shared page is a published layout, and an untrusted input next to a
driver that holds DMA without an IOMMU. It comes back as a new operation beside `WRITE` if a
device makes the copy or the round trip measurable, such as many channels at a high rate.

## Options refused for fork 0

- Driver pulls (it `CALL`s the client for the next chunk). A server that calls a client lets the
  client stall it, and a driver that a client can stall cannot keep a converter fed. Refused.
- The kernel mixes and converts, as FreeBSD does. It puts format and rate code in the
  kernel. FreeBSD's design is the one the other BSDs avoided, and nothing here needs it.
- A character-stream file, as Plan 9's `/dev/audio`. It is the ruled shape with a path for a name,
  and adds nothing to it.

## The forks that follow

Each is reversible while no program uses the contract. Forks 1 to 4 have rulings, and forks 5 to 7
are two-way doors with provisional answers. They run in order of how much depends on each:

1. The format. Ruled 2026-12-09 (UTC): the client proposes and reads back, as OpenBSD does.
   `OPEN` carries the format the client wants, the driver sets the nearest it can, and the reply
   carries the format actually set, the real rate included (48,340 Hz on radon, for example). There
   is no `FORMATS` operation, and a capability query can come later as a new operation without
   breaking anything. The driver converts nothing. The first contract carries signed 16-bit
   little-endian interleaved samples, one or two channels, and a mixer or a client library
   converts. PWMDAC's own binding names 16 bits and 48 kHz and under, which is where this starts.
   OpenBSD accepts a rate within 0.5 percent of the request. radon's audio clock comes out
   0.7 percent fast with the PLL left alone (appendix). So a contract that says "exact rate" would
   refuse the board's default, and one that reports the actual rate does not. Fuchsia's shape, a
   list the driver advertises and the client picks from, is prior art for that later query.
   The ruling refuses ALSA's constraint narrowing, for three reasons. Its rule vocabulary would become part
   of the contract. Most Linux programs wrap it into "propose and take the nearest" anyway. And
   radon has one format.
2. Underrun. Ruled 2026-12-09 (UTC): when the driver's ring runs dry, it plays silence and counts
   the frames it substituted. The stream continues, the next `WRITE` succeeds, and `POSITION`
   reports the count. The ruling refuses ALSA's stop on an xrun. A late chunk costs a gap exactly as long as
   it was late, and no program needs a recovery path. A program that wants to stop reads the count
   and sends `STOP`. A stop-on-underrun mode can come later as an `OPEN` option, which breaks
   nothing.
3. Buffer size and latency. Ruled 2026-12-09 (UTC): `OPEN` carries a buffer size and a block
   size in frames beside the format, and the reply carries what the driver actually set, by fork
   1's rule. The driver adjusts a request to its limits and never refuses one. The ring holds at
   least two blocks, a block lasts at least 1 ms, and the ring holds at most 64 KiB, as OpenBSD's
   do. The ceiling is provisional. A request of 0 means the driver's default, about 160 ms as
   sndiod's is, and the default is provisional too. A `WRITE` reply comes when a block frees, so the
   ring's length is how far ahead of the converter a client can be. At 48 kHz, 16-bit stereo,
   64 KiB is about 341 ms and 160 ms is about 30 KiB. Refused: one size the driver fixes for every
   client, as Redox and Genode do, and one knob for the whole system, as FreeBSD's
   `hw.snd.latency` is.
4. One holder per driver. Ruled 2026-12-09 (UTC): the driver accepts one `OPEN` at a time and
   refuses a second with `Busy`, from §325 (the error vocabulary the services speak on the wire).
   A mixer, a later milestone, holds the driver and serves this same contract to many clients.
   It keeps one window per client, scoped by the caller's badge (§256 (a server that keeps
   windows for many clients scopes each by the caller's badge)). A program cannot tell whether it holds the
   driver or the mixer, because that follows from the endpoint it was handed. Refused: a mixer
   with a contract of its own, as OpenBSD splits `sndiod`'s protocol from the device's, although
   libsndio gives a client one interface for both. Also refused: mixing in the driver, as NetBSD
   and FreeBSD do, because it would grow the program that holds DMA without an IOMMU. The first
   client is a tone program that holds the driver directly.
5. Where the contract lives. Provisional, a two-way door the maintainer settled on 2026-12-09
   (UTC): a module of `moho_abi`, named `audio_output` here, with an interface number, so the
   server and its clients import one definition. Name: provisional, and it goes to a later names
   round.
6. The DMA engine's owner. Provisional, a two-way door the maintainer settled on 2026-12-09 (UTC):
   the audio driver holds the AXI DMA engine alone. The engine has four channels, and the JH7110's
   other peripherals will want it. Nobody builds a service that owns the engine until a second user
   exists, and that service would be a milestone of its own. The engine's register page is one
   program's to map, so the later move is a spawn-layout change and not a contract change.
7. Capture and inter-IC sound (I2S). Provisional, a two-way door the maintainer settled on
   2026-12-09 (UTC): this contract is output only. Capture is a later contract of the same shape:
   a `READ` whose reply comes when frames are ready, and the same `POSITION`. The I2S path of
   milestone 1172 serves this same contract with another driver behind it.

## What the ruling sets moving

A lane writes `moho_abi::audio_output` (the verbs, the formats and the replies) and a host test that
checks both sides against it, then the PWMDAC driver behind it. The hardware work in the appendix
is the driver's list. That is milestone 1172's contract line.

## Reversibility

The contract becomes expensive to change once a second program follows it. Until then each later
fork is cheap to change. Fork 0 set the shape that every later program takes, and its
stricter answer leaves a shared ring open as a later addition.

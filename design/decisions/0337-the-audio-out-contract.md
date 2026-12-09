---
status: PROPOSED
raised: 2026-12-09
---

# 337. The audio-out contract

*The merge queue mints this section's number; 337 holds the place until then. Every name below is
provisional.*

Milestone 1172 (audio on radon: a tone out of the 3.5 mm jack, then inter-IC sound (I2S)) needs two programs to
agree on how sound crosses from one to the other: a driver that owns an audio device and a program
that has samples to play. nife has no such agreement. An agreement between programs is code both
sides import, and the form of it is an architect's call, because every later audio program is
written against it (§311 (a contract between programs is code, not prose)). Nothing is built on
this section. The hardware it must fit is in [`radon-audio-path.md`](0337-the-audio-out-contract/radon-audio-path.md),
and the prior art is in [`prior-art.md`](0337-the-audio-out-contract/prior-art.md).

## The ruling needed now

One question comes first, because every other fork follows from its answer. Should a client move
samples to the driver through a ring in shared memory that the client writes and the driver reads
(option A, recommended), or by sending a message per chunk of samples (option B)? The rest of this
page is that question's background. The later forks are listed after it, each with a
recommendation, and they wait for the first answer.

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

Two facts about radon, the one board this milestone targets, shape the choice. Both are read in the
appendix. The pulse-width-modulation digital-to-analog converter (PWMDAC) that drives the jack has
no interrupt line, and nothing read says its input queue holds more than a couple of samples. So
a processor feeding it one sample at a time must keep a 20.8 microsecond pace, which is not a
service's job. The chip's AXI DMA engine can feed it from memory instead and raises one interrupt
per finished block. The JH7110 also has no IOMMU, so the program that programs that engine can
reach all of memory (the appendix and `notes/dma.md` give the rule). That program is the audio
driver, never a client.

## The recommendation, option A: a ring in shared memory

The driver and its client share two things. The first is a **ring**: a contiguous run of frames,
inside the driver's DMA region, mapped read-write into the driver and the client. The client writes
samples at its write point, and the DMA engine reads them in a loop. The second is a **position
page**, mapped into both, holding three 64-bit counters, each written by exactly one side:

| word | writer | meaning |
|---|---|---|
| `written` | client | frames the client has put in the ring since `START` |
| `played` | driver | frames the converter has consumed since `START`, updated at every block boundary |
| `underruns` | driver | frames of silence the driver substituted |

The counters only grow, so no wraparound arithmetic can confuse a full ring with an empty one. The
driver clears each block of the ring after it has played it. If the client has not written a block
by the time the converter reaches it, the converter plays silence, `underruns` rises, and the
stream goes on. That is OpenBSD's rule (silence plus a counter), and Redox and Fuchsia's audio
servers also write silence when a client is late.

Control is a few messages, each a `CALL` that replies in a word or two, answering the errors of
§325 (the error vocabulary the services speak on the wire) and reserving operation 0 for the
version query:

- `FORMATS`: the formats the device plays, as a list the driver advertises.
- `OPEN(format, minimum frames)`: pick one advertised format and ask for a ring. The reply carries
  the ring's actual length, the block size (the unit in which `played` advances) and the actual
  sample rate, which the hardware may only approximate.
- `START` and `STOP`. `START` zeroes the counters and begins the loop. `STOP` finishes the current
  block and halts.
- `CLOSE`.

The client learns the position by reading the page, with no message. To sleep until a block frees
it waits on a notification the driver signals at each block boundary (§101 (notification objects:
async multiplexing without wait-any)). A notification is a doorbell and carries no count, so the
client reads `played` after it wakes.

What this buys. A late client cannot stall the driver or the converter, because the driver never
waits on it. Underrun detection needs no message. The DMA loop is a few descriptors that never
change after `START`, so the program that holds the engine runs the same short code for the life of
the stream. And a position the client can read at any moment lets a video program line its frames up
with the sound exactly, which a per-chunk reply cannot do.

What it costs. The client maps frames it shares with a driver, so the driver and the client must
treat the position page and the ring's bytes as input they do not trust. The driver reads only
`written`, clamps it to the ring, and treats the sample bytes as data, and the shared-page audit
(`notes/shared-page-audit.md`) is where the page's row goes. The client must write its samples
ahead of the converter by a margin it picks, which is the latency knob.

## Option B, one message per chunk

The client sends `WRITE(frames)` with the samples in a transfer region, as the block servers do. The
driver copies them into its own DMA buffer and replies when it has room. This is OpenBSD's and
Redox's shape, and it is the simpler one: no ring, no counters, no notification, no shared position.
Flow control comes free, since a full buffer holds the reply back.

It loses on three points that bear on this board. Underrun then depends on the client being
scheduled and its `CALL` served before the converter runs dry, so one slow thread breaks the sound.
The driver must copy every byte, which at 190 KiB a second costs nothing today but is a copy that
grows with the channel count and rate. And a position query is a message, so a video program pays a
round trip for something option A gives it for free. I would choose A if both cost the same work. B is less to build, and that
is the one point in its favor that is about effort.

## Options refused for the first fork

- **Driver pulls (it `CALL`s the client for the next chunk).** A server that calls a client lets the
  client stall it, and a driver that a client can stall cannot keep a converter fed. Refused.
- **The kernel mixes and converts, as FreeBSD does.** It puts format and rate code in the
  kernel. FreeBSD's design is the one the other BSDs avoided, and nothing here needs it.
- **A character-stream file, as Plan 9's `/dev/audio`.** It is option B with a path for a name.

## The forks that follow

Each is reversible while no program uses the contract, and each has a recommendation so the first
ruling can be answered alone. Ordered by how much depends on them:

1. **The format.** The driver advertises what it plays and the client picks, as Fuchsia does; the
   driver converts nothing. The first contract carries signed 16-bit little-endian interleaved
   samples, one or two channels, with the rate in the reply. A mixer or a client library converts.
   PWMDAC's own binding names 16 bits and 48 kHz and under, which is where this starts. OpenBSD
   accepts a rate within 0.5 percent of the request. radon's audio clock comes out 0.7 percent fast
   with the PLL left alone (appendix), so a contract that says "exact rate" would refuse the board's
   default, and one that reports the actual rate does not.
2. **Underrun.** Silence plus a counter, and the stream continues. ALSA stops the stream and makes
   the client prepare it again; that makes a gap from a single late block permanent until the client
   reacts, which a tone generator and a mixer both handle badly.
3. **Latency.** The client names a minimum number of frames and the driver returns a ring at
   least that long. A client that wants 10 ms asks for 512 frames at 48 kHz, the block size
   Genode and Redox use; the sndiod default is 160 ms.
4. **One holder per driver.** The driver serves one client at a time. Mixing many programs is a
   separate server that holds the driver and serves the same contract to its own clients, one
   window per client scoped by the caller's badge (§256 (a server that keeps windows for many
   clients scopes each by the caller's badge)). Every microkernel read here does it that way. The
   first lane's client is a tone program that holds the driver directly.
5. **Where the contract lives.** A module of `moho_abi`, named `audio_output` here, with an
   interface number, so the server and its clients import one definition. Name: provisional.
6. **The DMA engine's owner.** The AXI DMA engine has four channels and the JH7110's other
   peripherals will want it. The audio driver holds the engine alone until a second user exists.
   If one does, a service that owns the engine is a milestone of its own. Recommended: do not build
   that service for one user. Reversible, but the engine's register page is one program's to map,
   so the later move is a spawn-layout change and not a contract change.
7. **Capture and I2S.** This contract is output only. Capture is a second contract that shares the
   ring and position page. The inter-IC sound (I2S) path of milestone 1172 plays through the same
   contract with another driver behind it.

## What each reading of the first ruling does

If A: a lane writes `moho_abi::audio_output` (the verbs, the position page's layout, the formats) and
a host test that checks both sides against it, then the PWMDAC driver behind it. The
hardware work in the appendix is the driver's list. If B: the same lane writes the verbs and a
transfer region, and the driver owns the copy. If the architect wants neither: nothing is built, and
milestone 1172's contract line stays open.

## Reversibility

The contract becomes expensive to change once a second program is written against it. Until then
all of the above is cheap, which is why the forks after the first can be settled by the lane that
builds the contract and listed in its report. The first fork is the one that changes the shape
every later program must be written in.

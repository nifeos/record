---
status: DECIDED
raised: 2026-12-04
decided: 2026-12-04
ratified_by: calef
---

# 335. The signature algorithm of a signed build

*The merge queue mints this section's number; 335 holds the place until then.*

§220 (signed builds: a vendor signs, a developer self-signs) ruled where a signature lives, what
checks it and when, and how the owner trusts a key. It left one thing open: the algorithm and the
key encoding, which it names irreversible once anyone outside signs with them. This section
settles them.

The sources, read 2026-12-04, live in
[`prior-art.md`](0335-the-signature-algorithm-of-a-signed-build/prior-art.md).

## The decision

Decided 2026-12-04 (UTC): option A. Every signed build carries two signatures over the same
statement, Ed25519 and SLH-DSA-SHA2-128s, the SHA2 set, and passes only if both verify. The same
suite binds basalt's root keys, which §195 (a reviewed recipe vouches for a package) places on every
image as a removable trust line.

Approved 2026-12-04 (UTC) under §46 (thin primitives, whole subsystems and everything in between):
`ed25519-dalek`, `sha2` and RustCrypto's `slh-dsa` 0.2.0. `fips205` was not chosen. Two conditions
bind `slh-dsa`:

- The lane that builds A checks `slh-dsa` against the published FIPS 205 test vectors before the
  verifier takes it.
- `slh-dsa` has no independent audit; its first release appeared on 2026-12-03. The approval comes
  up again when an audit exists.

## Background

A signature lets a machine check that a file came from the holder of a private key. The owner
installs the matching public key once; from then on, any file the private key signed checks
against it, and a file anyone else signed does not. Ed25519, the scheme §220 built provisionally,
uses a 32-byte public key and a 64-byte signature.

Ed25519, ECDSA and RSA all rest on number-theory problems that a large enough quantum computer
solves with Shor's algorithm. Nobody has built one. If somebody does, they can compute the private
key from any public key, then sign whatever they like.

Under §220's S2 the installer checks a signature once, at install, and the system then knows the
installed file by its SHA-256 digest. Nothing checks that signature again, so a future quantum
computer cannot reach back and undo an install. What it can do is forge new signatures under any
key that machines still trust on the day it exists: new builds, and the rotation statements by which
an old key names its successor. A key that lives on deployed machines for years is the exposure, and
a root key that ships on an image is the longest-lived key there is.

NIST standardized two post-quantum signature families in 2024:

- ML-DSA (FIPS 204) rests on lattice problems. It is small and fast: a 2,420 to 4,627-byte
  signature. Most deployments chose it.
- SLH-DSA (FIPS 205) rests only on the hash function: a forger must find preimages or related
  properties of SHA-256. Its signature is large (7,856 bytes at the smallest set) and signing is
  slow. NIST's own announcement calls it "a backup method in case ML-DSA proves vulnerable".

A third kind, stateful hash signatures (LMS and XMSS, SP 800-208), rests on the hash alone and is
smaller, but each signature consumes a one-time key: signing twice from the same state lets anyone
forge. SP 800-208 calls them unsuitable "for general use" and requires signing inside a hardware
module that never exports the key.

A hybrid signs with two schemes and requires both. A forger must then break both: a classical
attacker cannot forge the Ed25519 half, and a quantum attacker cannot forge the post-quantum half.
RFC 10073 (composite ML-DSA, November 2026) states the rule: valid "if and only if all component
signatures were successfully validated".

## An example, signed and checked

A vendor builds `ls`. Its executable's SHA-256 is `D`.

1. The vendor forms §220's 54-byte statement: `"nife-signed-build-v1\0"`, then the algorithm byte,
   then `D`. Under option A the algorithm byte names the pair, not either scheme alone.
2. It signs the statement twice, once with each half of its key, and ships `ls` with `ls.sig` beside
   it: the 64-byte Ed25519 signature followed by the 7,856-byte SLH-DSA signature, 7,920 bytes.
3. The owner trusts the vendor with one line in the table beside the activation set:
   `key ed25519+slh-dsa-sha2-128s <128 hex digits> network <label>`. The 64-byte public key holds
   the Ed25519 key, then the SLH-DSA key.
4. At install, the installer hashes `ls`, rebuilds the statement, and checks both signatures
   against the line's key: about 1.2 ms on the measuring host. If either fails, the installer
   refuses and names which. If both pass, it records `D`, the key that vouched, and the ceiling, as
   §220 rules.
5. At spawn and at every boot the progenitor checks nothing but the digest lookup, as today. No
   signature code runs in the progenitor or at boot.

A rotation statement ("key K names key K2") goes through the same two signatures. Under §195 the
image's distribution root arrives as a line of the same form, and its rotations follow section 6.1
of the TUF specification: a threshold of the old root's keys signs the new root.

## What the tree already does

- §220 built Ed25519 provisionally through `ed25519-dalek` 2.2.0, and its trust line spells
  `key ed25519`. No outside party has signed anything, and no key ships in an image.
- `cryptography_provider` carries `ed25519-dalek` for TLS, outside the main workspace.
- The architect approved `ml-kem` 0.3.4 on 2026-12-04 for the TLS provider's key exchange alone,
  the X25519MLKEM768 hybrid that nifeos/record#421 records. The tree holds no post-quantum signature
  crate.
- Milestone 858 (Fork 9) plans `rust-tuf` with RustCrypto verifiers for basalt's metadata.
- The statement carries an algorithm byte, so a later suite needs no new statement format.

## Prior art

| system | what it signs with today | post-quantum | read |
|---|---|---|---|
| OpenBSD `signify` | Ed25519; a new key per release, made a release ahead | none found | signify.c; the BSDCan paper |
| FreeBSD `pkg` | RSA by default, ECDSA, EdDSA | ML-DSA-87 signer in pkg 2.9.0, 2026-11-04 | pkg-key(8); release notes |
| NetBSD releases | OpenPGP over the hash list | none found | release notes |
| Linux module signing | RSA, ECDSA P-384 | ML-DSA-44/65/87 since 7.0 | kernel documentation |
| Android verified boot | RSA 2048 to 8192 | none | avbtool's algorithm table |
| UEFI Secure Boot | RSA; the 2011 certificates expire in 2026, and vendors replace them on deployed machines | none verified | Microsoft's notice |
| OpenTitan | ECDSA P-256 with SLH-DSA (its root keys page); the current spec pairs it with ML-DSA-87 | hybrid, both required | root keys and secure boot pages |
| Debian | OpenPGP, RSA 4096 archive keys | RFC 9980 defines ML-DSA+Ed25519 (MUST) and SLH-DSA (MAY); not deployed | keyring; RFC 9980 |
| Fedora and RHEL | OpenPGP v4 | RHEL 10.1 preview signs with ML-DSA-87+Ed448; SLH-DSA "not yet implemented" | release notes |
| OpenSSH | Ed25519 | `ssh-mldsa44-ed25519` on in 10.6, both required | release notes |
| Mothma, an individual draft (June 2026) | not deployed | Ed25519 with SLH-DSA-SHAKE-128s or 128f, both required: the closest precedent for A | draft-josefsson-cfrg-mothma-01 |
| Sigstore | ECDSA P-256 and Ed25519 among its algorithms | ML-DSA, experimental, "chosen over SLH-DSA for its smaller signature size" | protobuf-specs; blog |
| TUF | names rsassa-pss, ed25519, ecdsa-p256, allows others | none in the specification | specification |
| Cargo | crates carry no signature | rust-lang/rfcs#3724 (TUF) open since 2024 | the RFC |

Standards: NIST IR 8547 (final, October 2026) deprecates EdDSA and ECDSA after 2030 and disallows
them after 2035. CNSA 2.0 names LMS and XMSS for software and firmware signing, preferred from 2025
and exclusive by 2030.

The strongest BSD precedent has two parts. OpenBSD's `signify` shows that one small Ed25519 key per
release, with no revocation and no web of trust, suffices for an operating system's own builds.
FreeBSD's `pkg` 2.9.0 is the first BSD to ship a post-quantum signer, and it chose ML-DSA-87 alone,
not a hybrid. Linux, the cross-check, also chose ML-DSA.

Where nife differs. Almost every deployment that chose ML-DSA did so for size: a TLS or SSH
handshake carries the signature on every connection, and Sigstore names size as the reason. A signed
build carries its signature once, beside a file of hundreds of kilobytes, and S2 checks it once.
That is the firmware case, where verification is rare and a root lives for the life of the device.
Hardware roots of trust chose hash-based schemes there: OpenTitan with SLH-DSA, CNSA 2.0 with LMS
and XMSS. nife has no hardware module to hold LMS state, so the stateless hash scheme fits.

## What each option costs, measured

Measured 2026-12-04 on an x86_64 Linux host, not on a target, with the crates each option would ask
for (release build, LTO). The `no_std` column is the text of a verify-only function built for
`aarch64-unknown-none-softfloat` (opt-level `s`, LTO, `panic = abort`), on the same terms as §220's
Ed25519 figure.

| scheme | public key | signature | verify | sign | `no_std` verifier |
|---|---|---|---|---|---|
| Ed25519 (`ed25519-dalek` 2.2.0) | 32 B | 64 B | 57 µs | not timed | 24,220 B |
| SLH-DSA-SHA2-128s (`slh-dsa` 0.2.0) | 32 B | 7,856 B | 1.10 ms | 1.13 s | 18,889 B |
| SLH-DSA-SHA2-128f | 32 B | 17,088 B | 3.37 ms | 53 ms | not built |
| SLH-DSA-SHA2-192s | 48 B | 16,224 B | 1.70 ms | 1.94 s | not built |
| ML-DSA-44 (`ml-dsa` 0.1.2) | 1,312 B | 2,420 B | 123 µs | not timed | not built |
| ML-DSA-65 | 1,952 B | 3,309 B | 167 µs | not timed | 15,437 B |
| ML-DSA-87 | 2,592 B | 4,627 B | 259 µs | not timed | not built |

The sizes come from FIPS 204 Table 2 and FIPS 205 Table 2, and the crates produced exactly those
sizes. On eBACS (an Intel Core Ultra 5 125H), Ed25519 verifies in 98,880 cycles and SPHINCS+-128s
in 1,762,746, a ratio of about eighteen, close to the nineteen measured here. An SLH-DSA key may sign
2^64 messages; a vendor signing every build for a century does not approach it. Nobody has measured
target cycles or stack depth on any of the three architectures.

## The options

### A. Ed25519 and SLH-DSA-SHA2-128s, both required

A 64-byte key, a 7,920-byte signature, about 1.2 ms to check, about 1.1 s to sign. A forger must
break SHA-256 and Ed25519 together. Crates, approved under §46 with the conditions above:
`ed25519-dalek`, `slh-dsa` 0.2.0 and `sha2`. `fips205` 0.5.0 was the alternative, not chosen.

### B. Ed25519 and ML-DSA, both required

ML-DSA-44, 65 or 87; what OpenSSH, RFC 9980 and RFC 10073 do. With ML-DSA-65: a 1,984-byte key, a
3,373-byte signature, about 0.22 ms. Lattice mathematics is younger, and a key of 1,984 bytes makes a
trust line 3,968 hex digits long. Asks: `ed25519-dalek`, `ml-dsa` 0.1.2 (or `fips204`), `sha2`.

### C. Ed25519 alone, a post-quantum suite added later

What §220 built, with the algorithm byte as the way out. The smallest and fastest. Its weakness is
the rotation: if a quantum computer arrives while machines trust Ed25519 keys, the old key's
signature on a new key proves nothing, because the attacker can forge it too. Every machine then
needs a new key by hand. Asks: `ed25519-dalek`.

### D. SLH-DSA alone

Rests on the hash function only and needs no curve code. It loses the classical half's defense
against a bug in a one-day-old crate. Asks: `slh-dsa`, `sha2`.

### E. ML-DSA alone

FreeBSD's choice. Rests on lattices alone, with no classical half. Asks: `ml-dsa`.

### F. ECDSA P-256

Its crate says its curve arithmetic "has never been independently audited", and it resists a
quantum computer no better than Ed25519. Refused.

### Refused, not listed above: LMS and XMSS

A signing machine that loses its state, restores a backup or runs two builders at once lets every
attacker forge. SP 800-208 requires a hardware module for them, and nife's signers are ordinary
build hosts.

## Why A

A is the stricter option, and its cost lands where the design has room.

- The strongest assumption. SLH-DSA adds only one assumption the tree already relies on: SHA-256
  resists preimages, and S2 pins every install by SHA-256 anyway. Ed25519 covers the classical
  case. Neither half rests on lattices.
- The cost lands where S2 left slack. 7.9 KB once per build and 1.1 ms once per install are small
  beside the file and the fetch. Signing at 1.1 s happens once per release.
- The verifier is simple. Checking SLH-DSA is hashing and tree walking. The lattice verifiers in
  Rust have a record: `pqcrypto`'s AVX2 ML-DSA verifier accepts bad signatures (RUSTSEC-2026-0586,
  unpatched) and `libcrux-ml-dsa` had two advisories of the same kind. The RustCrypto `ml-dsa`
  advisory concerns signing, not verifying.
- It keeps the root's door open. A key under A survives both a quantum computer and a lattice
  break, so the old key can still sign the new one. C forfeits that the day Ed25519 falls, and the
  root on deployed images is the key that pays.

The case against, which the ruling weighed:

- The field chose ML-DSA. FreeBSD, Linux, OpenSSH, Sigstore, RFC 9980's required pair and
  OpenTitan's current spec all lead with it. No RFC pairs SLH-DSA with Ed25519; only an individual
  draft, Mothma, does, with the SHAKE sets. Under A, nife's suite is its own, and `rust-tuf` needs a scheme it does
  not ship. Nobody has yet measured whether that needs a fork of `rust-tuf`.
- `slh-dsa` 0.2.0 appeared on crates.io on 2026-12-03 and says it "has never been independently
  audited". Under A that risk stays bounded: a bug that accepts a bad SLH-DSA signature still meets
  a correct Ed25519 check, until a quantum computer exists. The approval requires a check against FIPS
  205's test vectors.
- B was a fair choice and would also have held the door open. The difference is the assumption:
  A takes the strictest one over matching the field.

The choice is not about effort: A costs more work than C and about the same as B.

## The key encoding

The encoding A takes. The suite name and the byte value are provisional names until an outside
party signs with them:

- Suite name in the trust line: `ed25519+slh-dsa-sha2-128s`. The key is 64 bytes in 128 hex digits,
  Ed25519 first.
- Algorithm byte in the statement: 1 for this suite, and 0 never valid. Both halves sign the byte,
  so nobody can lift one half out and present it as a signature of another suite.
- Signature file: the Ed25519 signature, then the SLH-DSA signature, with no framing; the suite
  fixes both lengths.
- SLH-DSA in FIPS 205's pure mode with an empty context string: the statement already carries the
  domain. Mothma puts its own name in the context instead, to the same end.
- The SHA2 set, not SHAKE, and this stays. Mothma and RFC 9980 name only SHAKE sets, so SHA2 gives
  up their identifiers. It gives up no compatibility nife has, though: neither defines §220's
  statement, and Mothma signs a nested message under SHA3-256 that nife's layout does not follow.
  What SHA2 keeps is one hash family. The statement carries a SHA-256 digest and S2 pins by it, so
  a break of SHA-256 already breaks the design; SHAKE would add a second assumption without
  removing the first. SHAKE was slower here, too: 1.15 ms to verify 128s against 0.79 ms for SHA2
  in the same run. If a common identifier comes to matter more than one hash family, SHAKE-128s
  costs the same size and only a new algorithm byte.

## The seven questions

1. What else this section weighed: options B to F and LMS/XMSS, each with its reason.
2. The analogous case in this tree: the TLS provider offers a hybrid key exchange, X25519 with
   ML-KEM, both required (nifeos/record#421); this takes the same stance for signatures.
3. Prior art: read and cited in the appendix.
4. The premise: the request that raised this section cited a survey in the record. None exists, so
   this section made it from primary sources.
5. Cost: the measured table. Target cycles, stack depth and the installer's size remain unmeasured.
6. Reversibility: below.
7. At equal cost: yes for A over C and over B.

## What changes later if the choice proves wrong

Nothing carries a signature yet, so today changing suites costs nothing. The door closes
when an outside party signs a build or a basalt root ships on an image, and closes harder each year
after.

- A proves too strict (the size or a target's speed hurts): add a suite under a new algorithm byte,
  and each key signs its successor under A, which still holds. Cost: a second verifier for a time.
- B, had lattices fallen, would have rotated keys under the Ed25519 half while it held. If a quantum
  computer existed by then too, the rotation would be unsafe and keys would go by hand.
- C, had a quantum computer arrived before every key moved, would have needed every trusted key and
  every image's root replaced out of band, on every machine. UEFI showed that cost in 2026: vendors
  had to replace the 2011 certificates on deployed firmware by update, and nobody had broken those
  keys.
- A, and SHA-256 falls: the digest pinning of S2 falls with it, so the whole design moves to a new
  hash, signatures included.

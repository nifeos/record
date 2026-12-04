---
status: PROPOSED
raised: 2026-12-04
---

# 335. The signature algorithm of a signed build

*The merge queue mints this section's number; 335 holds the place until then.*

§220 (signed builds and scoped key trust) ruled where a signature lives, what checks it and when,
and how the owner trusts a key. It left one thing open: the algorithm and the key encoding. It
names the choice irreversible once anyone outside signs with it. This section asks it.

The sources, read 2026-12-04, are in [`prior-art.md`](0335-the-signature-algorithm-of-a-signed-build/prior-art.md).

## The question

Which signature scheme does a signed build carry, and in what form does an owner's trust line name
the key? The same choice binds basalt's root keys, which §195 (a recipe vouches and the owner may
overrule) places on every image as a removable trust line.

Recommended: option A, two signatures over the same statement, Ed25519 and SLH-DSA-SHA2-128s, and
a build passes only if both verify.

## Background

A signature lets a machine check that a file came from the holder of a private key. The owner
installs the matching public key once; from then on, any file the private key signed checks
against it, and a file anyone else signed does not. Ed25519, the scheme §220 provisionally built,
uses a 32-byte public key and a 64-byte signature.

Ed25519, ECDSA and RSA all rest on number-theory problems that a large enough quantum computer
solves with Shor's algorithm. Nobody has built one. If one is built, its owner can compute the
private key from any public key, then sign whatever it likes.

Under §220's S2 a signature is checked once, at install, and the installed file is then known by its
SHA-256 digest. A signature already checked is never checked again, so a future quantum computer
cannot reach back and undo an install. What it can do is forge new signatures under any key that
machines still trust on the day it exists: new builds, and the rotation statements by which an old
key names its successor. A key that lives on deployed machines for years is the exposure, and a root
key shipped on an image is the longest-lived key there is.

NIST standardized two post-quantum signature families in 2024:

- **ML-DSA** (FIPS 204) rests on lattice problems. It is small and fast: a 2,420 to 4,627-byte
  signature. It is the scheme most deployments chose.
- **SLH-DSA** (FIPS 205) rests only on the hash function: a forger must find preimages or related
  properties of SHA-256. Its signature is large (7,856 bytes at the smallest set) and signing is
  slow. NIST's own announcement calls it "a backup method in case ML-DSA proves vulnerable".

A third kind, stateful hash signatures (LMS and XMSS, SP 800-208), is hash-based and smaller, but
each signature consumes a one-time key: signing twice from the same state lets anyone forge.
SP 800-208 says they "are not suitable for general use" and requires signing inside a hardware
module that never exports the key.

A **hybrid** signs with two schemes and requires both. A forger must then break both: a classical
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
   `key ed25519+slh-dsa-sha2-128s <128 hex digits> network <label>`. The 64-byte public key is the
   Ed25519 key then the SLH-DSA key.
4. At install, the installer hashes `ls`, rebuilds the statement, and checks both signatures
   against the line's key: about 1.2 ms on the measuring host. Either failing refuses the install
   and names which. Both passing records `D`, the key that vouched, and the ceiling, as §220 rules.
5. At spawn and at every boot the progenitor checks nothing but the digest lookup, as today. No
   signature code runs in the progenitor or at boot.

A rotation statement ("key K names key K2") is signed and checked the same way. Under §195 the
image's distribution root arrives as a line of the same form, and its rotations follow TUF §6.1:
the new root is signed by a threshold of the old root's keys.

## What the tree already does

- §220 provisionally built Ed25519 through `ed25519-dalek` 2.2.0, and its trust line spells
  `key ed25519`. No outside party has signed anything, and no key ships in an image.
- `cryptography_provider` carries `ed25519-dalek` for TLS, outside the main workspace.
- `ml-kem` 0.3.4 was approved 2026-12-04 for the TLS provider's key exchange alone, the
  X25519MLKEM768 hybrid that nifeos/record#421 records. No post-quantum signature crate is in the
  tree.
- Milestone 858 (Fork 9) plans `rust-tuf` with RustCrypto verifiers for basalt's metadata.
- The statement carries an algorithm byte, so a second suite can be added later without a new
  statement format.

## Prior art

| system | what it signs with today | post-quantum | read |
|---|---|---|---|
| OpenBSD `signify` | Ed25519; a new key per release, made a release ahead | none found | signify.c; the BSDCan paper |
| FreeBSD `pkg` | RSA by default, ECDSA, EdDSA | ML-DSA-87 signer in pkg 2.9.0, 2026-11-04 | pkg-key(8); release notes |
| NetBSD releases | OpenPGP over the hash list | none found | release notes |
| Linux module signing | RSA, ECDSA P-384 | ML-DSA-44/65/87 since 7.0 | kernel documentation |
| Android verified boot | RSA 2048 to 8192 | none | avbtool's algorithm table |
| UEFI Secure Boot | RSA; the 2011 certificates expire in 2026 and are being replaced on deployed machines | none verified | Microsoft's notice |
| OpenTitan | ECDSA P-256 with SLH-DSA (Earl Grey root keys); the current spec pairs it with ML-DSA-87 | hybrid, both required | root_keys and secure_boot pages |
| Debian | OpenPGP, RSA 4096 archive keys | RFC 9980 defines ML-DSA+Ed25519 (MUST) and SLH-DSA (MAY); not deployed | keyring; RFC 9980 |
| Fedora and RHEL | OpenPGP v4 | RHEL 10.1 preview signs with ML-DSA-87+Ed448; SLH-DSA "not yet implemented" | release notes |
| OpenSSH | Ed25519 | `ssh-mldsa44-ed25519` enabled in 10.6, both required | release notes |
| Sigstore | ECDSA P-256 and Ed25519 among its algorithms | ML-DSA marked experimental, "chosen over SLH-DSA for its smaller signature size" | protobuf-specs; blog |
| TUF | rsassa-pss, ed25519, ecdsa-p256 named; "not restricted" | none in the specification | specification |
| Cargo | crates are not signed | rust-lang/rfcs#3724 (TUF) open since 2024 | the RFC |

Standards: NIST IR 8547 (final, October 2026) deprecates EdDSA and ECDSA after 2030 and disallows
them after 2035. CNSA 2.0 names LMS and XMSS for software and firmware signing, preferred from 2025
and exclusive by 2030.

The strongest BSD precedent is two parts. OpenBSD's `signify` shows that one small Ed25519 key per
release, with no revocation and no web of trust, is enough for an operating system's own builds.
FreeBSD's `pkg` 2.9.0 is the first BSD to ship a post-quantum signer, and it chose ML-DSA-87 alone,
not a hybrid. Linux, the cross-check, also chose ML-DSA.

Where nife differs. Almost every deployment that chose ML-DSA did so for size: a TLS or SSH
handshake carries the signature on every connection, and Sigstore names size as the reason. A signed
build carries its signature once, beside a file that is already hundreds of kilobytes, and S2
checks it once. That is the firmware case, where verification is rare and a root lives for the life
of the device. Hardware roots of trust chose hash-based schemes there: OpenTitan's Earl Grey with
SLH-DSA, CNSA 2.0 with LMS and XMSS. nife has no hardware module to hold LMS state, so the
stateless hash scheme is the one that fits.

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

Sizes are FIPS 204 Table 2 and FIPS 205 Table 2, and the crates produced exactly those sizes. On
eBACS (an Intel Core Ultra 5 125H), Ed25519 verifies in 98,880 cycles and SPHINCS+-128s in
1,762,746, a ratio of about eighteen, close to the nineteen measured here. An SLH-DSA key may sign 2^64 messages; a vendor signing every build
for a century does not approach it. Target cycles and stack depth are unmeasured on all three
architectures.

## The options

**A. Ed25519 and SLH-DSA-SHA2-128s, both required.** A 64-byte key, a 7,920-byte signature, about
1.2 ms to check, about 1.1 s to sign. A forger must break SHA-256 and Ed25519 together. Asks under
§46 (the bar for a third-party crate): `ed25519-dalek` (already provisional), `slh-dsa` 0.2.0, and
`sha2`. `fips205` 0.5.0 is the alternative to `slh-dsa`.

**B. Ed25519 and ML-DSA, both required** (44, 65 or 87). What OpenSSH, RFC 9980 and RFC 10073 do.
With ML-DSA-65: a 1,984-byte key, a 3,373-byte signature, about 0.22 ms. Lattice mathematics is
younger, and a key of 1,984 bytes makes a trust line 3,968 hex digits long. Asks: `ed25519-dalek`,
`ml-dsa` 0.1.2 (or `fips204`), `sha2`.

**C. Ed25519 alone, a post-quantum suite added later through the algorithm byte.** What §220 built.
The smallest and fastest. Its weakness is the rotation: if a quantum computer arrives while
Ed25519 keys are trusted, the old key's signature on a new key proves nothing, because the attacker
can forge it too. Every machine then needs a new key delivered by hand. Asks: `ed25519-dalek`.

**D. SLH-DSA alone.** Rests on the hash function only and needs no curve code. It loses the
classical half's defense against a bug in a one-day-old crate. Asks: `slh-dsa`, `sha2`.

**E. ML-DSA alone.** FreeBSD's choice. Rests on lattices alone, with no classical half. Asks: `ml-dsa`.

**F. ECDSA P-256.** Its crate says its curve arithmetic "has never been independently audited", and it
is no stronger against a quantum computer than Ed25519. Refused.

**Refused, not listed above: LMS and XMSS.** A signing machine that loses its state, restores a
backup or runs two builders at once forges for every attacker. SP 800-208 requires a hardware
module for them, and nife's signers are ordinary build hosts.

## Recommendation

A, because it is the stricter option and its cost lands where the design has room.

- **The strongest assumption.** SLH-DSA adds only one assumption the tree already relies on:
  SHA-256 resists preimages, and S2 pins every install by SHA-256 anyway. Ed25519 covers the
  classical case. Neither half rests on lattices.
- **The cost lands where S2 put slack.** 7.9 KB once per build and 1.1 ms once per install are
  small beside the file and the fetch. Signing at 1.1 s happens once per release.
- **The verifier is simple.** Checking SLH-DSA is hashing and tree walking. The lattice verifiers
  in Rust have a record: `pqcrypto`'s AVX2 ML-DSA verifier accepts bad signatures
  (RUSTSEC-2026-0586, unpatched) and `libcrux-ml-dsa` had two advisories of the same kind. The
  RustCrypto `ml-dsa` advisory concerns signing, not verifying.
- **It keeps the root's door open.** A key under A survives both a quantum computer and a lattice
  break, so the old key can still sign the new one. C forfeits that the day Ed25519 falls, and the
  root on deployed images is the key that pays.

The case against, stated fully:

- The field chose ML-DSA. FreeBSD, Linux, OpenSSH, Sigstore, RFC 9980's required pair and
  OpenTitan's current spec all lead with it, and no IETF document pairs SLH-DSA with Ed25519. Under
  A, nife's suite is its own, and TUF's `rust-tuf` would need a scheme it does not ship. Whether that
  needs a fork of `rust-tuf` is not yet measured.
- `slh-dsa` 0.2.0 was published 2026-12-03 and says it "has never been independently audited".
  Under A that risk is bounded: a bug that accepts a bad SLH-DSA signature still meets a correct
  Ed25519 check, until a quantum computer exists. FIPS 205's test vectors would be part of the
  §46 ask.
- B is a fair choice and would also hold the door open. The difference is the assumption. If the
  architect values matching the field over the strictest assumption, B with ML-DSA-65 is the
  alternative this section would build.

Is the recommendation about effort? No. A costs more work than C and about the same as B.

## The key encoding

Proposed with A, provisional until ruled:

- Suite name in the trust line: `ed25519+slh-dsa-sha2-128s`. The key is 64 bytes in 128 hex digits,
  Ed25519 first.
- Algorithm byte in the statement: 1 for this suite. Byte 0 is never valid. Because the byte is inside
  what both halves sign, a half cannot be lifted out and presented as a signature of another suite.
- Signature file: the Ed25519 signature, then the SLH-DSA signature, with no framing; the suite fixes
  both lengths.
- SLH-DSA in FIPS 205's pure mode with an empty context string: the statement already carries the
  domain.

## The seven questions

1. What else was considered: options B to F and LMS/XMSS, each with its reason.
2. The analogous case in this tree: the TLS provider offers a hybrid key exchange, X25519 with
   ML-KEM, both required (nifeos/record#421); this takes the same stance for signatures.
3. Prior art: read and cited in the appendix.
4. The premise: the request that raised this section cited a survey in the record. None exists, so
   this section made it from primary sources.
5. Cost: the measured table. Target cycles, stack depth and the installer's size are unmeasured.
6. Reversibility: below.
7. At equal cost: yes for A over C and over B.

## What changes later if the choice is wrong

Nothing is signed yet, so today every option is free to change. The door closes when an outside
party signs a build or a basalt root ships on an image, and closes harder each year after.

- **A was too strict** (the size or a target's speed hurts): add a suite under a new algorithm byte,
  and each key signs its successor under A, which still holds. Cost: a second verifier carried for
  a time.
- **B was chosen and lattices fall:** keys rotate under the Ed25519 half while it holds, to a new
  suite. If a quantum computer exists by then too, the rotation is unsafe and keys go by hand.
- **C was chosen and a quantum computer arrives before every key has moved:** every trusted key and
  every image's root is replaced out of band, on every machine. This is the UEFI lesson of 2026: the
  2011 certificates had to be replaced on deployed firmware by update, and those keys were not
  even broken.
- **A was chosen and SHA-256 falls:** the digest pinning of S2 falls with it, so the whole design
  moves to a new hash, signatures included.

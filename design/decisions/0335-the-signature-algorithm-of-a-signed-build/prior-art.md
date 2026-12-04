# Prior art for §335, read 2026-12-04

The sources behind [§335 (the signature algorithm of a signed build)](../0335-the-signature-algorithm-of-a-signed-build.md),
read 2026-12-04. The main page is complete without it. Each line names what the source says and
where; a line read only through a summary or a search result says so.

## BSD

- OpenBSD `signify`. One algorithm, Ed25519: `signify.c` defines `PKALG "Ed"`, a 42-byte public
  key file and a 74-byte signature file
  (<https://raw.githubusercontent.com/openbsd/src/master/usr.bin/signify/signify.c>,
  <https://man.openbsd.org/signify>). `-C` checks a signed SHA256 list. The BSDCan paper
  (<https://www.openbsd.org/papers/bsdcan-signify.html>): each key belongs to one release and signs
  only that release's artifacts; "After each release of OpenBSD, we generate a new
  key pair for the release after next"; "Revocation is probably a cure worse than the disease"; "No
  web of trust." This reading found no post-quantum plan.
- OpenSSH (an OpenBSD project). Release notes (<https://www.openssh.org/releasenotes.html>):
  10.4 (2026-07-06) added experimental composite ML-DSA-44 with Ed25519, "as specified in
  draft-miller-sshm-mldsa44-ed25519-composite-sigs"; 10.6 (2026-10-06) enabled `ssh-mldsa44-ed25519`
  for all; 10.6p2 (2026-11-05) allowed it as a CA signature algorithm. Key exchange has defaulted to
  `mlkem768x25519-sha256` since 10.0. <https://www.openssh.org/pq.html>: for signatures, the only
  urgency is to retire every classical signature key before a quantum computer arrives.
- FreeBSD `pkg`. `pkg.conf(5)`'s `SIGNATURE_TYPE` is `NONE`, `PUBKEY` or `FINGERPRINTS`
  (<https://man.freebsd.org/cgi/man.cgi?query=pkg.conf>); `pkg-key(8)` offers `rsa` (the default),
  `ecdsa` and `eddsa` (<https://man.freebsd.org/cgi/man.cgi?query=pkg-key>). pkg 2.9.0, released
  2026-11-04 (<https://github.com/freebsd/pkg/releases/tag/2.9.0>): "add an ML-DSA-87 signer", with
  `pkg key --create -t mldsa` to make a key, `--sign-type mldsa` to sign a repository, and SHA512
  as the digest. ML-DSA alone; no hybrid. `freebsd-update` signs with an RSA key named
  by its fingerprint.
- NetBSD. An OpenPGP signature covers each release's hash list
  (<https://www.netbsd.org/releases/formal-10/NetBSD-10.0.html>). Signed binary packages remain a
  project idea (<https://wiki.netbsd.org/projects/project/Make_signed_binary_pkgs_for_NetBSD_happen/>).
  This reading found no post-quantum plan.

## Linux, the cross-check

- Module signing (<https://docs.kernel.org/admin-guide/module-signing.html>): the facility "only
  supports the RSA, NIST P-384 ECDSA and NIST FIPS-204 ML-DSA" algorithms. ML-DSA-44, 65 and 87
  arrived in Linux 7.0. This reading found no SLH-DSA.
- Debian. apt moved to Sequoia's `sqv` for verification
  (<https://metadata.ftp-master.debian.org/changelogs/main/a/apt/unstable_NEWS>). The trixie archive
  and security keys are RSA 4096. RFC 9980 (<https://www.rfc-editor.org/info/rfc9980>), post-quantum
  OpenPGP: ML-DSA-65 with Ed25519 MUST, ML-DSA-87 with Ed448 SHOULD, SLH-DSA-SHAKE-128s, 128f and
  256s MAY. Sequoia has post-quantum pre-releases
  (<https://sequoia-pgp.org/blog/2025/11/15/202511-post-quantum-cryptography/>).
- Fedora and RHEL. RPM 6.0 in Fedora 43 accepts OpenPGP v6 and several signatures, with v4
  signing the default (<https://fedoraproject.org/wiki/Changes/RPM-6.0>). Red Hat's preview signs
  with ML-DSA-87 and Ed448; SLH-DSA is "not yet implemented"
  (<https://developers.redhat.com/articles/2025/10/07/signing-rpm-packages-using-quantum-resistant-cryptography>).

## Boot and firmware

- Android verified boot. `avbtool`'s algorithm table holds SHA256 and SHA512 with RSA 2048, 4096
  and 8192 only, and a rollback index
  (<https://android.googlesource.com/platform/external/avb/+/refs/heads/main/avbtool.py>). No
  elliptic curve or post-quantum entry.
- UEFI Secure Boot. Microsoft's notice (<https://support.microsoft.com/help/5062710>): the KEK CA
  2011 expires 2026-06-24, the UEFI CA 2011 2026-06-27, and the Windows Production PCA 2011
  2026-10-19, each replaced by a 2023 certificate on machines already in the field. A post-quantum
  composite for Secure Boot reached this reading only secondhand, and §335 does not rely on it.
- OpenTitan. The root keys page
  (<https://opentitan.org/book/sw/device/silicon_creator/rom/doc/root_keys.html>) requires hybrid
  secure boot "based on ECDSA-P256-SHA256 and SLH-DSA", with SPHINCS+-SHA2-128s, at 40 bytes of
  one-time-programmable memory per key. The current secure boot specification
  (<https://opentitan.org/book/doc/security/specs/secure_boot/>) pairs ECDSA-P256 with ML-DSA-87,
  accelerated by its big-number coprocessor. Why it changed was not found.

## Supply chains

- TUF (<https://theupdateframework.github.io/specification/latest/>): names `rsassa-pss-sha256`,
  `ed25519` and `ecdsa-sha2-nistp256`, and is not restricted to the schemes it names.
  Its section 6.1: a threshold of the old root's keys, and of the new root's own, signs a new root. No post-quantum
  scheme in the specification.
- Sigstore. `sigstore_common.proto` lists `PKIX_ECDSA_P256_SHA_256`, `PKIX_ED25519` and ML-DSA
  44, 65 and 87, the last marked experimental
  (<https://raw.githubusercontent.com/sigstore/protobuf-specs/main/protos/sigstore_common.proto>).
  The 2025 post (<https://blog.sigstore.dev/post-quantum-2025/>): ML-DSA "chosen over SLH-DSA for
  its smaller signature size".
- Cargo. rust-lang/rfcs#3724, "Implement The Update Framework (TUF) for Project Signing", is open
  since 2024-10-31 (<https://github.com/rust-lang/rfcs/pull/3724>). That crates carry no signature today
  is the RFC's premise, not checked separately.
- Others, for scale. OpenSSL 3.5 (2025-04-08) carries ML-DSA and SLH-DSA
  (<https://openssl-library.org/post/2025-04-08-openssl-35-final-release>). Apple's CryptoKit offers
  ML-DSA-65 and 87 (<https://support.apple.com/guide/security/secc7c82e533/web>); this reading found no
  post-quantum code signing.

## Standards

- FIPS 205 (<https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf>), Table 2: SHA2-128s, a
  32-byte public key and a 7,856-byte signature; 128f, 32 and 17,088; 192s, 48 and 16,224; 256s, 64
  and 29,792. each key pair signs at most 2^64 messages. Security "relies on the presumed
  difficulty of finding preimages for hash functions as well as several related properties of the
  same hash functions."
- FIPS 204 (<https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.204.pdf>), Table 2: ML-DSA-44,
  1,312 and 2,420 bytes, category 2; ML-DSA-65, 1,952 and 3,309, category 3; ML-DSA-87, 2,592 and
  4,627, category 5.
- RFC 8032 (<https://www.rfc-editor.org/rfc/rfc8032.txt>): Ed25519 keys are 32 bytes and
  signatures 64.
- NIST's announcement (<https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards>):
  SLH-DSA uses "a different math approach than ML-DSA", as "a backup method in case ML-DSA proves
  vulnerable."
- SP 800-208 (<https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-208.pdf>):
  stateful hash signatures "are not suitable for general use because they require careful state
  management that is often difficult to assure"; two signatures from one one-time key make forgery
  "computationally feasible"; signing belongs in hardware modules that "shall not allow for the
  export of private keying material."
- NIST IR 8547, final, October 2026 (<https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf>),
  Table 2: ECDSA, EdDSA and RSA "Deprecated after 2030, Disallowed after 2035". It calls a signature
  dual when verification "requires all of the component signatures to be successfully verified".
- CNSA 2.0 (the NSA's 2022 advisory, read through an archived copy; the original returned an
  error): LMS and XMSS for "digitally signing firmware and software"; "Software and firmware
  signing: begin transitioning immediately, support and prefer CNSA 2.0 by 2025, and exclusively use
  CNSA 2.0 by 2030." The 2024 FAQ, which reportedly allows ML-DSA-87 for software signing and does
  not approve SLH-DSA, reached this reading only through a forum thread
  (<https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/LjxXXEOzgZ4>) and is not relied on.
- RFC 10073 (<https://www.rfc-editor.org/rfc/rfc10073.txt>), composite ML-DSA, a Proposed
  Standard: valid "if and only if all component signatures were successfully validated". It pairs
  ML-DSA-44 and 65 with Ed25519. No RFC pairs SLH-DSA with Ed25519; RFC 9909
  defines SLH-DSA alone in X.509 (<https://www.rfc-editor.org/info/rfc9909>).

- Mothma, draft-josefsson-cfrg-mothma-01
  (<https://datatracker.ietf.org/doc/draft-josefsson-cfrg-mothma/>), an individual Internet-Draft
  with intended status Informational, dated 2026-06-24 and expiring 2026-12-26, read from
  <https://www.ietf.org/archive/id/draft-josefsson-cfrg-mothma-01.txt>. Its section 11.2 defines
  Mothma-Ed25519-SLH-DSA-SHAKE-128S and 128F (and Ed448 with SHAKE-256S and 256F); it names no
  SHA2 set of SLH-DSA. Verification takes "the logical AND" of both outputs. The construction
  hashes with SHA3-256, signs `(r,h)` with the traditional key and `(s1,r,h)` with the
  post-quantum key, and sets the SLH-DSA context to the Mothma name. RFC 9980 likewise names only
  SHAKE sets of SLH-DSA.

## Speed, outside this tree

- eBACS, supercop-20261018, an Intel Core Ultra 5 125H
  (<https://bench.cr.yp.to/results-sign/amd64-meteorbig.html>), median cycles to verify 59 bytes:
  Ed25519 98,880; `dilithium2` (ML-DSA-44's predecessor) 74,347; SPHINCS+-SHA256-128s 1,762,746;
  128f 4,313,561. To sign: Ed25519 26,603; SPHINCS+-128s 718,078,801. These are the round-3 SPHINCS+
  parameters, not FIPS 205's.

## The crates, as asks

Read from crates.io and the RustSec advisory database on 2026-12-04.

| crate | version | state |
|---|---|---|
| `ed25519-dalek` | 2.2.0 in the tree; 3.0.0 is current | needs `curve25519-dalek` 5.1.0 or later, for RUSTSEC-2026-0620 (its AVX-512 backend) |
| `slh-dsa` (RustCrypto) | 0.2.0, 2026-12-03 | "has never been independently audited!"; `no_std`, verify needs no random source; no advisory |
| `fips205` | 0.5.0 | `no_std`, no heap, NIST test vectors; one maintainer; no advisory |
| `ml-dsa` (RustCrypto) | 0.1.2 | not audited; RUSTSEC-2025-0144, a timing leak in signing, patched |
| `fips204` | 0.5.0 | as `fips205` |
| `pqcrypto-*` | | unmaintained; RUSTSEC-2026-0586, its AVX2 ML-DSA verifier accepts bad signatures, unpatched. Refused |
| `libcrux-ml-dsa` | 0.0.12 | four advisories, two of them a verifier accepting invalid signatures |
| `aws-lc-rs` | 1.19 | ML-DSA without SLH-DSA, `std` only, a C toolchain. Refused |
| `sha2` | 0.11.3 | crates.io yanked 0.11.2 |

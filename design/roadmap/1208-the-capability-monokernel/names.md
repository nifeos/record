# 1208: the kernel's name, the candidates and their checks

The appendix to [milestone 1208](../1208-the-capability-monokernel.md), for door 1. Every candidate
here is an option, not a ruling.

The checks ran on 2026-12-01 (UTC). crates.io answered through
`https://crates.io/api/v1/crates/<name>` with a generic User-Agent. GitHub answered through
`gh api users/<name>` and a repository name search; the `.org` domain through public DNS, the
registry's RDAP and `whois`. One web search each looked for an operating system or kernel of the
name.

| candidate | what it is | crates.io | GitHub | `.org` | an OS or kernel of that name | weakness |
|---|---|---|---|---|---|---|
| `batholith` | a large single body of intrusive igneous rock | free (`batholith_kernel` free too) | a user, no repositories; 6 repositories by name, the largest a Minecraft world generator | not registered (`whois`: domain not found) | none found | spelling; sits above the Moho, not below |
| `peridotite` | the rock of the upper mantle, directly below the Moho | free | an organization with 3 repositories; 10 repositories by name, none an OS | registered | none; Fuchsia once had a layer named Peridot, a near collision in the same field | says nothing about the kernel's shape |
| `pallasite` | a stony-iron meteorite: nickel-iron and olivine in one body, thought to form where a core meets its mantle | free | a user with 15 repositories; 10 by name | registered since 2021, renewal due 2026-12-27 | none found; the nearest is Pallas, an unrelated application platform | the metaphor needs explaining |
| `craton` | the old, stable core of a continent | free | a user with 1 repository; 86 repositories by name, among them an archived OpenStack project, an RV32 microcontroller and a software HSM | registered since 2001 | none found, but the RISC-V microcontroller of the same name sits in the same field | crowded; a continent's core is crust, not a kernel's place |
| `dunite` | a rock that is almost one mineral, olivine | free | a user with 2 repositories; 68 by name, most for Duniter, a currency | registered in 2025 | none found | the "one mineral" sense is obscure, and the name reads as a misspelling of Duniter |
| `mantle` | the layer below the Moho | taken, a blockchain programming model, last released 2019 | an organization | registered since 2003 | AMD's Mantle graphics API | well known for something else; listed to record why it lost |

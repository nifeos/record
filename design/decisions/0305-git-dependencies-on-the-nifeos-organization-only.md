---
status: DECIDED
raised: 2026-10-17
decided: 2026-10-17
ratified_by: calef
---

# 305. Git dependencies are allowed on `nifeos/*` and `partsfoundry/*` only, pinned to a landed commit or a release tag

Raised by the soak for the crates nife publishes itself (milestones 813 to 821). The ruling of
2026-10-17 (UTC) agreed to the maintainer's proposal that each such crate first operates
as its own repository, consumed by nife from that repository, until evidence shows its API and its
cut are settled. A crate that has left this tree is a dependency of nife that no registry serves, so
`deny.toml`'s `unknown-git = "deny"` with an empty `allow-git` had to give way.

Since 2026-12-26 (UTC) the soak does not need nife as a consumer: a version may publish before nife
builds against it (calef's ruling,
[nifeos/measured_boot#18 (comment)](https://github.com/nifeos/measured_boot/pull/18#issuecomment-8100363184)).

## The decision

A dependency of this tree may be a git dependency when all three hold:

1. The URL is `https://github.com/nifeos/<repository>` or
   `https://github.com/partsfoundry/<repository>`. No other host and no other organization.
2. It is pinned by `tag` to a release tag of that repository, or by `rev` to a full commit that has
   landed on that repository's main. Use a `rev` only while the crate has no release tag. Never a
   branch, never a commit on an unmerged branch. Ruled 2026-12-25 (UTC) on nifeos/nife#5357 and
   [2026-12-26 (UTC) on nifeos/record#901](https://github.com/nifeos/record/pull/901#issuecomment-8080928267).
3. The repository is a component or a crate of this project, not a mirror or a fork of someone
   else's code.

A tag is safe as a pin because a ruleset on every crate repository lets only the release app
create, move or delete a `v*` tag, and `Cargo.lock` records the exact commit the tag names.
Dependabot moves a `tag` pin to a newer release tag; it leaves a `rev` pin alone. A crate on
crates.io comes from crates.io by version, so this git form ends for a crate when it publishes.

The partsfoundry organization holds the library crate repositories, which transfer to it from
nifeos one at a time (2026-11-24 UTC); nife and basalt stay in nifeos. The advance approval of our
own crates as dependencies covers the same crates at their partsfoundry address (2026-11-25 UTC),
so a crate is first-party in either organization, and its move does not change the rules for
depending on it.

`deny.toml` enforces the first: `[sources.allow-org]` admits the organizations above on GitHub and
`unknown-git = "deny"` refuses every other git source. cargo-deny does not check the second, so the
pull request that adds or bumps a `rev` pin cites the landed commit as `<org>/<repo>@<sha>` and
review checks it. For a `tag` pin, the commit `Cargo.lock` records beside the tag is the citation,
because Dependabot writes no other.

This is the same rule basalt applies to its pins and the workspace's cross-repository rule applies
to a bump: land in the repository that owns the code first, then bump the pin in a separate pull
request. The dependency is recorded on the blocked side only (§201 (one roadmap until a citation has to cross, and the blocked side declares the dependency)).

## What this does not allow

- A git dependency on anyone else's repository, a fork included. A third-party crate comes from
  crates.io under §46 (thin primitives or whole subsystems; we write everything in between) or is vendored.
- A `path` dependency standing in for the move. The soak counts only if the crate leaves this
  tree; the exit criteria are in the roadmap blocks for milestones 813 to 821.

## Alternatives refused

- Leave `allow-git` empty and publish first. Publishing locks the name and every published
  version, and the cut is the part most likely to change. Irreversible, and the evidence the soak
  gathers does not exist yet.
- Allow any git source with a `rev`. The check exists to notice a dependency quietly repointed
  at a fork. An organization allow-list keeps that property; a blanket allow loses it.
- A local registry or vendored copy of each crate. Vendoring is for code that needs a patch
  (§46, thin primitives or whole subsystems). A first-party crate that is the unit under test needs its own history and its own CI,
  which a vendored copy hides.

## BUGS

- cargo-deny cannot check that a `rev` is an ancestor of the repository's main, or that a `tag` is
  a release tag the release app made. A `rev` rests on the bump pull request citing the landed
  commit, and a `tag` on the repository's tag ruleset, which is rung four of the mechanisms
  ladder.
- Crates published later move from a git pin to a registry version; that is a separate pull
  request per crate and is not covered here.

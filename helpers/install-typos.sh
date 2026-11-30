#!/bin/sh
#
# helpers/install-typos.sh: put the pinned typos binary in a directory, verified, for CI.
#
#     helpers/install-typos.sh <bindir>
#
# Name: provisional, minted 2026-11-30 (UTC) by lane/typos-install-618.
#
# The version and the checksum have one home, here. The lint and typos-cache workflows key their
# cache on this file's hash, so a bump here is a new cache entry and the old binary is never
# restored under the new pin.
#
# A binary already in <bindir> at the pinned version (a cache hit) is kept and nothing is fetched.
# Otherwise the release archive comes from GitHub's release download, which redirects to
# release-assets.githubusercontent.com. That host answers with non-standard statuses while GitHub
# is degraded: on 2026-11-30 (UTC) it returned HTTP 618 to four lint jobs in eleven minutes, a
# status others have seen it send with the body `jwt:expired` when it refuses the signed URL the
# redirect carries. curl's `--retry` does not count such a status as transient, so the retry here
# is a loop of our own over any non-200 answer, with backoff, waiting about four minutes in all. A checksum mismatch is never retried: a wrong archive is not a flake. Each
# failure prints the status, the host and the start of the body, so the next odd status is
# diagnosed from the log instead of guessed at.

set -eu

VERSION=1.51.1
SHA256=93c301fd4120ff076e2cc2a6d6a61cab4a4bdb81899287c0938b452e56d1f454
TARBALL="typos-v${VERSION}-x86_64-unknown-linux-musl.tar.gz"
URL="https://github.com/crate-ci/typos/releases/download/v${VERSION}/${TARBALL}"

[ $# -eq 1 ] || { echo "usage: helpers/install-typos.sh <bindir>" >&2; exit 2; }
bindir=$1
mkdir -p "$bindir"

if [ -x "$bindir/typos" ] && [ "$("$bindir/typos" --version)" = "typos-cli $VERSION" ]; then
	echo "install-typos: typos $VERSION already in $bindir (cache hit), nothing fetched"
	exit 0
fi

tmp=$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/install-typos.XXXXXX")
trap 'rm -rf "$tmp"' EXIT HUP INT TERM

attempt=1
for delay in 10 20 40 60 90 0; do
	code=$(curl -sS -L --connect-timeout 20 --max-time 120 -o "$tmp/$TARBALL" \
		-w '%{http_code} %{url_effective}' "$URL" 2>"$tmp/curl.err") || code="curl-failed"
	status=${code%% *}
	if [ "$status" = 200 ]; then
		break
	fi
	host=$(printf '%s' "${code#* }" | sed -n 's|^https://\([^/]*\)/.*|\1|p')
	echo "install-typos: attempt $attempt: HTTP $status from ${host:-?}: $(cat "$tmp/curl.err")" \
		"$(head -c 200 "$tmp/$TARBALL" 2>/dev/null | tr -c '[:print:]' ' ')" >&2
	if [ "$delay" -eq 0 ]; then
		echo "::error::install-typos: could not download typos $VERSION after $attempt attempts;" \
			"GitHub's release download is failing (see https://www.githubstatus.com). Rerun later." >&2
		exit 1
	fi
	sleep "$delay"
	attempt=$((attempt + 1))
done

if ! echo "$SHA256  $tmp/$TARBALL" | sha256sum -c - >/dev/null; then
	echo "::error::install-typos: $TARBALL does not match the pinned sha256 $SHA256" >&2
	exit 1
fi
tar -xzf "$tmp/$TARBALL" -C "$bindir" ./typos
got=$("$bindir/typos" --version)
[ "$got" = "typos-cli $VERSION" ] ||
	{ echo "::error::install-typos: the archive holds '$got', not typos-cli $VERSION" >&2; exit 1; }
echo "install-typos: typos $VERSION installed in $bindir after $attempt attempt(s)"

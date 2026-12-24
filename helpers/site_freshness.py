#!/usr/bin/env python3
"""helpers/site_freshness.py: the daily question of how old the live nifeos.org is.

    python3 helpers/site_freshness.py                       print FRESH or STALE, exit 0
    python3 helpers/site_freshness.py --report              also open or close the issue
    python3 helpers/site_freshness.py --max-age-hours N     the limit, 48 by default
    python3 helpers/site_freshness.py --selftest            no network; script/lint runs it

Run daily by .github/workflows/site-freshness.yml, which lives here and not beside the site's
build: a schedule cannot report its own absence (nifeos/nifeos.org#25).

**Why the live site.** GitHub Pages sets `Last-Modified` to the time of the last deploy, so one
request covers every way to miss a rebuild: a schedule that did not start, a red build and a
failed deploy. A list of runs shows only the runs that started.

An unreachable site, a missing header and an unparsable one are stale, because none can be told
from a missed rebuild. The message never repeats the server's text: it is posted by
`github-actions[bot]`, a trusted author.

The report is one issue labeled `site-stale`. It is opened when the site is stale and closed when
it is fresh again. A `gh` failure exits non-zero.

Name: provisional, minted 2026-12-24 (UTC) by lane/site-freshness, as are the workflow
`site-freshness.yml`, the label `site-stale` and the lint section `site_freshness`.

BUGS

- **An organization-wide stop silences this too.** This repository's schedules also stopped from
  2026-12-14 to 2026-12-16 (nifeos/nifeos.org#25). The report comes only once they start again.
- **The age is that of the last deploy, not of the record.** A rebuild that deploys an old record
  reads as fresh.
- **A CDN answers the request**, so a deploy can take some minutes to show.
"""

import argparse
import contextlib
import datetime
import email.utils
import io
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

SITE = "https://nifeos.org/"
MAX_AGE_HOURS = 48
LABEL = "site-stale"
TITLE = "nifeos.org has not been rebuilt for two days"
REPOSITORY = "nifeos/record"

TIMEOUT_SECONDS = 20
TRIES = 3
SECONDS_BETWEEN_TRIES = 20


def read_last_modified(url):
    """(header or None, problem or None). `problem` never carries the server's text."""
    problem = None
    for attempt in range(TRIES):
        if attempt:
            time.sleep(SECONDS_BETWEEN_TRIES)
        try:
            request = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
                return response.headers.get("Last-Modified"), None
        except urllib.error.HTTPError as error:
            problem = "HTTP %d" % error.code
        except Exception as error:
            problem = type(error).__name__
    return None, problem


def judge(header, problem, now, max_age_hours):
    """(stale, message). Fresh only when the header parses and is at most `max_age_hours` old."""
    if problem is not None:
        return True, "%s could not be read: %s." % (SITE, problem)
    if header is None:
        return True, "%s sent no Last-Modified header." % SITE
    try:
        modified = email.utils.parsedate_to_datetime(header)
        if modified.tzinfo is None:
            modified = modified.replace(tzinfo=datetime.timezone.utc)
        modified = modified.astimezone(datetime.timezone.utc)
        age = now - modified
    except (TypeError, ValueError, OverflowError):
        return True, "%s sent a Last-Modified header that does not parse." % SITE
    message = "%s was last deployed at %s, %d hours ago; the limit is %d hours." % (
        SITE, modified.strftime("%Y-%m-%dT%H:%MZ"), age // datetime.timedelta(hours=1),
        max_age_hours)
    fresh = age <= datetime.timedelta(hours=max_age_hours)
    return not fresh, message


def issue_body(message):
    """The fields are those of the Work form, which triage needs before it makes an issue ready."""
    return (
        "### Customer\n\nReaders of nifeos.org.\n\n"
        "### Driver\n\n%s The site is meant to be rebuilt daily.\n\n"
        "### Scope\n\nFind why the site was not rebuilt, and rebuild it.\n\n"
        "### Acceptance\n\nThe site is fresh again, and this issue closes itself.\n\n"
        "### Dependencies\n\nNone.\n\n"
        "### Priority\n\nHigh\n\n"
        "### Details\n\n"
        "To see whether a scheduled run failed or never started:\n\n"
        "    gh run list -R nifeos/nifeos.org -w site.yml -L 5\n\n"
        "To rebuild now:\n\n"
        "    gh workflow run site.yml -R nifeos/nifeos.org\n\n"
        "For a schedule that never started, landing a change to its `cron` line on main registers "
        "it again (nifeos/nifeos.org#25).\n\n"
        "This issue closes itself when the site is fresh.\n" % message
    )


def report(stale, message, backend):
    """Open the issue for a stale site, close it for a fresh one, and otherwise write nothing."""
    numbers = backend.open_issues()
    if stale:
        if numbers:
            print("site-freshness: an issue labeled %s is already open (#%d)" % (LABEL, numbers[0]))
            return
        backend.create_label()
        backend.open_issue(TITLE, issue_body(message))
        return
    for number in numbers:
        backend.comment(number, message)
        backend.close(number)


class GhBackend:
    def _gh(self, *args):
        return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout

    def open_issues(self):
        out = self._gh("issue", "list", "--repo", REPOSITORY, "--label", LABEL, "--state", "open",
                       "--limit", "100", "--json", "number")
        return sorted(issue["number"] for issue in json.loads(out))

    def create_label(self):
        try:
            self._gh("label", "create", LABEL, "--repo", REPOSITORY,
                     "--description", "the live site has not been rebuilt")
        except subprocess.CalledProcessError as error:
            if "already exists" not in error.stderr:
                raise

    def open_issue(self, title, body):
        print(self._gh("issue", "create", "--repo", REPOSITORY, "--label", LABEL,
                       "--title", title, "--body", body).strip())

    def comment(self, number, body):
        self._gh("issue", "comment", str(number), "--repo", REPOSITORY, "--body", body)

    def close(self, number):
        self._gh("issue", "close", str(number), "--repo", REPOSITORY)


class FixtureBackend:
    """Stands in for GhBackend: `numbers` are the open issues, `writes` what `report` did."""

    def __init__(self, numbers):
        self.numbers, self.writes = numbers, []

    def open_issues(self):
        return list(self.numbers)

    def create_label(self):
        self.writes.append(("create_label",))

    def open_issue(self, title, body):
        self.writes.append(("open_issue", title, body))

    def comment(self, number, body):
        self.writes.append(("comment", number, body))

    def close(self, number):
        self.writes.append(("close", number))


def selftest():
    now = datetime.datetime(2026, 1, 10, 12, 0, tzinfo=datetime.timezone.utc)

    def aged(hours):
        return email.utils.format_datetime(now - datetime.timedelta(hours=hours), usegmt=True)

    failed = []

    def check(name, passed):
        if not passed:
            failed.append(name)

    def stale(header, problem=None):
        return judge(header, problem, now, MAX_AGE_HOURS)[0]

    check("age 47 hours is fresh", not stale(aged(47)))
    check("age 48 hours is fresh", not stale(aged(48)))
    check("age 49 hours is stale", stale(aged(49)))
    check("no header is stale", stale(None))
    check("unparsable header is stale", stale("not a date"))
    check("a problem is stale", stale(None, "HTTP 503"))
    check("an unparsable header's text is absent from the message",
          "zebra" not in judge("zebra", None, now, MAX_AGE_HOURS)[1])

    check("a problem is named in the message",
          "HTTP 503" in judge(None, "HTTP 503", now, MAX_AGE_HOURS)[1])

    body = issue_body("the message")
    headings = ("Customer", "Driver", "Scope", "Acceptance", "Dependencies", "Priority")
    check("the issue body carries the Work form's fields and the message",
          all("### %s\n" % heading in body for heading in headings) and "the message" in body)

    def writes(is_stale, numbers):
        backend = FixtureBackend(numbers)
        with contextlib.redirect_stdout(io.StringIO()):
            report(is_stale, "the message", backend)
        return backend.writes

    check("stale with no open issue creates the label and opens one",
          writes(True, []) == [("create_label",),
                               ("open_issue", TITLE, issue_body("the message"))])
    check("stale with an open issue writes nothing", writes(True, [7]) == [])
    check("fresh with an open issue comments on each and closes each",
          writes(False, [7, 9]) == [("comment", 7, "the message"), ("close", 7),
                                    ("comment", 9, "the message"), ("close", 9)])
    check("fresh with no open issue writes nothing", writes(False, []) == [])

    if failed:
        for name in failed:
            print("site-freshness: selftest FAILED: %s" % name)
        return 1
    print("site-freshness: selftest ok")
    return 0


def whole_number(text):
    if not (text.isascii() and text.isdigit()):
        raise argparse.ArgumentTypeError("must be a whole number, 0 or more")
    return int(text)


def main(argv):
    parser = argparse.ArgumentParser(description="Say whether the live nifeos.org is stale.")
    parser.add_argument("--report", action="store_true", help="open or close the issue")
    parser.add_argument("--max-age-hours", type=whole_number, default=MAX_AGE_HOURS, metavar="N")
    parser.add_argument("--selftest", action="store_true", help="fixtures only, no network")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    header, problem = read_last_modified(SITE)
    now = datetime.datetime.now(datetime.timezone.utc)
    stale, message = judge(header, problem, now, args.max_age_hours)
    print("site-freshness: %s: %s" % ("STALE" if stale else "FRESH", message), flush=True)
    if args.report:
        try:
            report(stale, message, GhBackend())
        except subprocess.CalledProcessError as error:
            print("site-freshness: gh failed: %s" % error.stderr.strip(), file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

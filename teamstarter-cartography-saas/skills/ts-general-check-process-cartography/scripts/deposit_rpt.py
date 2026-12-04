#!/usr/bin/env python3
"""Deposit maps in the Cartography of the Teamstarter platform, with the person's own token.

    export TS_TOKEN=<the person's token>          # never in a file nor on the command line
    python3 deposit_rpt.py <map>.rpt.yaml [<other map>.rpt.yaml …] --config rpt-config.yaml
    python3 deposit_rpt.py <map>.rpt.yaml --url https://<instance>   # without a configuration
    python3 deposit_rpt.py <map>.rpt.yaml --config rpt-config.yaml --json   # the answers as JSON

The address of the platform is `intake.platform` of the organization's configuration
(`https://<instance>/<tag>`); `--url` or the variable TS_URL replace it. The token is the person's
token for the Teamstarter connector, read from TS_TOKEN: the deposit is made in their name, with
the origin « Connecteur » (`channel: CONNECTOR`). Each file is one call of `cartographyDepositCreate`
on `/api/token/read-write`, then the script waits for its integration (`--wait`, 60 s by default;
0 not to wait) and prints, per file:

- the status: RECEIVED (integration in progress), INTEGRATED, PARTIALLY_INTEGRATED (an element waits
  for an admin), DUPLICATE (the same file was already deposited, nothing changes) or REFUSED;
- `pageUrl`, the link of « Ma carte » on this deposit, to give to the person as it is;
- the errors of a refused file and the warnings of an accepted one (a task without `job`), each
  `{path, code}`, to show to the person;
- once integrated, the counts: created, updated, unchanged, waiting for an admin, not integrated;
  for PARTIALLY_INTEGRATED, each element that waits for an admin, with the reason (nothing of it
  is written until an admin decides).

Exit code 0 when every file is accepted (DUPLICATE included), 1 when a file is refused, 2 when the
script could not deposit (no address, no token, the platform unreachable, an error without a
deposit): the skill then gives the file to the person and names « Ma carte » (SKILL.md, step 7).
« Cartographie dans Teamstarter », story 6.3 (TEA-3526).
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

MOUNT = "/api/token/read-write"
WAITING = "RECEIVED"
ACCEPTED = ("RECEIVED", "INTEGRATED", "PARTIALLY_INTEGRATED", "DUPLICATE")
CREATE_FIELDS = "id status channel fileName errors warnings pageUrl"
COUNT_FIELDS = ("createdCount", "updatedCount", "unchangedCount", "pendingCount",
                "notIntegratedCount")
COUNT_LABELS = ("created", "updated", "unchanged", "waiting for an admin", "not integrated")


class DepositError(Exception):
    """The script could not deposit: exit code 2, with this message."""


class Client:
    """The private API of the platform, with a token: `/api/token/read-write`."""

    def __init__(self, url, token, timeout=60):
        self.endpoint = url.rstrip("/") + MOUNT
        self.token, self.timeout = token, timeout

    def query(self, query, variables=None):
        body = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
        request = urllib.request.Request(self.endpoint, data=body, method="POST", headers={
            "Authorization": f"Bearer {self.token}", "Content-Type": "application/json",
            # The CSRF guard of Apollo refuses a request without one of these.
            "Apollo-Require-Preflight": "true", "x-apollo-operation-name": "rpt"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise DepositError(f"{self.endpoint}: HTTP {e.code} "
                               f"{e.read().decode('utf-8', 'replace')[:500]}")
        except urllib.error.URLError as e:
            raise DepositError(f"{self.endpoint}: {e.reason}")
        if data.get("errors"):
            raise DepositError("; ".join(e.get("message", "") for e in data["errors"]))
        return data["data"]


def platform_of(config_path):
    """`intake.platform` of an rpt-config.yaml, or None."""
    if not config_path:
        return None
    try:
        import yaml
    except ImportError:
        raise DepositError("PyYAML is missing to read the configuration: run "
                           "`pip install pyyaml`, or give the address with --url.")
    with open(config_path, encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}
    intake = config.get("intake") if isinstance(config, dict) else None
    platform = intake.get("platform") if isinstance(intake, dict) else None
    return platform if isinstance(platform, str) and platform.strip() else None


def instance_of(address):
    """`https://<instance>` from `https://<instance>/<tag>` (or from the instance itself)."""
    parts = urllib.parse.urlsplit(address.strip())
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise DepositError(f"« {address} » is not an address of the platform "
                           "(https://<instance>/<tag>).")
    return f"{parts.scheme}://{parts.netloc}"


def client_from(args, environ=os.environ):
    address = args.url or environ.get("TS_URL") or platform_of(args.config)
    if not address:
        raise DepositError("No address of the platform: the configuration has no "
                           "intake.platform, and neither --url nor TS_URL is given.")
    token = environ.get("TS_TOKEN")
    if not token:
        raise DepositError("No token: set TS_TOKEN to the person's token for the Teamstarter "
                           "connector (never in a file nor on the command line).")
    return Client(instance_of(address), token)


def deposit(client, path):
    with open(path, encoding="utf-8") as f:
        content = f.read()
    entry = {"fileName": os.path.basename(path), "content": content, "kind": "CARD"}
    done = client.query(
        "mutation rpt($d: cartographyDepositInput!) { cartographyDepositCreate("
        f"cartographyDeposit: $d) {{ {CREATE_FIELDS} }} }}", {"d": entry})
    return done["cartographyDepositCreate"]


def wait_for_integration(client, row, seconds, pause=2.0, sleep=time.sleep, clock=time.monotonic):
    """The deposit with its counts, once its job has run or after `seconds`."""
    deadline = clock() + seconds
    fields = "id status " + " ".join(COUNT_FIELDS)
    current = dict(row)
    while True:
        rows = client.query(f"query rpt($w: SequelizeJSON) {{ cartographyDeposit(where: $w) "
                            f"{{ {fields} }} }}", {"w": {"id": row["id"]}})["cartographyDeposit"]
        if rows:
            current.update(rows[0])
        if current["status"] != WAITING or clock() >= deadline:
            return current
        sleep(pause)


def pending_elements(client, row):
    """The elements of a deposit that wait for an admin: `{localKey, reason}`."""
    rows = client.query("query rpt($w: SequelizeJSON) { cartographyDepositElement(where: $w) "
                        "{ localKey reason } }", {"w": {"depositId": row["id"],
                                                         "outcome": "PENDING"}})
    return rows["cartographyDepositElement"]


def as_list(value):
    if not value:
        return []
    return value if isinstance(value, list) else [value]


def describe(row):
    """The lines a person reads for one deposit."""
    lines = [f"{row.get('fileName')}: {row['status']}, channel {row.get('channel')}"]
    if row.get("pageUrl"):
        lines.append(f"  pageUrl: {row['pageUrl']}")
    for kind in ("errors", "warnings"):
        for item in as_list(row.get(kind)):
            if isinstance(item, dict):
                text = f"{item.get('path')} — {item.get('code')}"
                if item.get("message"):
                    text += f": {item['message']}"
            else:
                text = str(item)
            lines.append(f"  {kind[:-1]}: {text}")
    if row["status"] == WAITING:
        lines.append("  integration still in progress: the link shows it as it ends")
    elif any(row.get(field) is not None for field in COUNT_FIELDS):
        counts = ", ".join(f"{label} {row.get(field) or 0}"
                           for field, label in zip(COUNT_FIELDS, COUNT_LABELS))
        lines.append(f"  integration: {counts}")
    for element in row.get("pending") or []:
        lines.append(f"  waiting for an admin: {element.get('localKey')} — {element.get('reason')}")
    return lines


def run(args, client, out=sys.stdout):
    results = []
    for path in args.maps:
        row = deposit(client, path)
        if row["status"] == WAITING and args.wait > 0:
            row = wait_for_integration(client, row, args.wait)
        if row["status"] == "PARTIALLY_INTEGRATED":
            row["pending"] = pending_elements(client, row)
        results.append(row)
        if not args.json:
            # Printed file by file: a deposit already made is said even if the next one fails.
            out.write("\n".join(describe(row)) + "\n")
    if args.json:
        json.dump(results, out, ensure_ascii=False, indent=2)
        out.write("\n")
    return 0 if all(row["status"] in ACCEPTED for row in results) else 1


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("maps", nargs="+", help="the .rpt.yaml files to deposit")
    parser.add_argument("--config", help="the organization's rpt-config.yaml (intake.platform)")
    parser.add_argument("--url", help="the platform, https://<instance>[/<tag>]")
    parser.add_argument("--wait", type=int, default=60,
                        help="seconds to wait for the integration (0: do not wait)")
    parser.add_argument("--json", action="store_true", help="print the answers as JSON")
    args = parser.parse_args(argv)
    missing = [path for path in args.maps if not os.path.isfile(path)]
    if missing:
        parser.error(f"file not found: {', '.join(missing)}")
    try:
        return run(args, client_from(args))
    except DepositError as e:
        sys.stderr.write(f"Not deposited: {e}\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())

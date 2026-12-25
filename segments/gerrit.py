"""Print the listener's Gerrit changes and reviews from read-only `gerrit query` calls, trimmed to the window."""

import datetime
import json
import os
import subprocess
import sys

settings = json.loads(os.environ["PODCAST_SETTINGS"])
since = datetime.datetime.fromisoformat(os.environ["PODCAST_SINCE"]).timestamp()
hours = os.environ["PODCAST_LOOKBACK_HOURS"]

QUERIES = {
    "Open changes of the listener": "owner:self status:open",
    "Open changes where the listener is a reviewer": "reviewer:self -owner:self status:open",
    "Changes of the listener merged in the window": f"owner:self status:merged -age:{hours}h",
}


def query(q):
    """query runs one read-only gerrit query over SSH and returns the changes without the stats line."""
    cmd = [
        "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", "-p", str(settings.get("port", 29418)),
        f"{settings['user']}@{settings['host']}",
        "gerrit", "query", "--format=JSON", "--current-patch-set", "--comments", f"'{q} limit:50'",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=40)
    if proc.returncode != 0:
        sys.exit(f"gerrit query {q!r} failed: {proc.stderr.strip()}")
    rows = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    return [row for row in rows if row.get("type") != "stats"]


def trim(change):
    """trim keeps the fields a brief needs: votes on the current patch set and messages from the window."""
    patch_set = change.get("currentPatchSet", {})
    return {
        "number": change["number"],
        "subject": change["subject"],
        "project": change["project"],
        "url": change["url"],
        "owner": change["owner"].get("username"),
        "wip": change.get("wip", False),
        "last_updated": datetime.datetime.fromtimestamp(change["lastUpdated"]).isoformat(timespec="minutes"),
        "patch_set": patch_set.get("number"),
        "votes": [
            {"label": a["type"], "value": a["value"], "by": a.get("by", {}).get("username")}
            for a in patch_set.get("approvals", [])
        ],
        "messages_in_window": [
            {
                "at": datetime.datetime.fromtimestamp(c["timestamp"]).isoformat(timespec="minutes"),
                "by": c.get("reviewer", {}).get("username"),
                "message": c["message"][:600],
            }
            for c in change.get("comments", [])
            if c["timestamp"] >= since
        ],
    }


print(f"Listener's Gerrit user: {settings['user']}")
for title, q in QUERIES.items():
    print(f"\n## {title} ({q})")
    for change in query(q):
        print(json.dumps(trim(change), ensure_ascii=False))

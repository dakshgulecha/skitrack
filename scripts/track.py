import json
import os
import urllib.request
from datetime import datetime, timezone

API = "https://api.scratch.mit.edu"
DATA = "data/data.json"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "scratch-analytics-tracker"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_comments(author, pid):
    out, offset = [], 0
    while True:
        page = get(f"{API}/users/{author}/projects/{pid}/comments?limit=40&offset={offset}")
        out += [
            {
                "id": c["id"],
                "author": c["author"]["username"],
                "content": c["content"],
                "created": c["datetime_created"],
                "replies": c.get("reply_count", 0),
            }
            for c in page
        ]
        if len(page) < 40:
            return out
        offset += 40


def main():
    pid = os.environ["PROJECT_ID"]
    p = get(f"{API}/projects/{pid}")
    s = p["stats"]
    data = {"snapshots": []}
    if os.path.exists(DATA):
        with open(DATA) as f:
            data = json.load(f)
    if data.get("project", {}).get("id") != pid:
        data = {"snapshots": []}
    data["project"] = {"id": pid, "title": p["title"], "author": p["author"]["username"]}
    data["snapshots"].append({
        "t": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "views": s["views"],
        "loves": s["loves"],
        "favorites": s["favorites"],
    })
    data["comments"] = fetch_comments(p["author"]["username"], pid)
    os.makedirs("data", exist_ok=True)
    with open(DATA, "w") as f:
        json.dump(data, f)


main()

"""Refresh the README's publications and awards from the master CV.

The master CV lives in hathimazman/drhathim.com (cv.yaml), whose build
publishes cv/cv.json. This script rewrites the README between the
<!-- cv:...:start --> / <!-- cv:...:end --> markers. Run by the
"Sync from CV" workflow; can also be run locally:
    python3 scripts/sync_cv.py [path/to/cv.json]
"""
import json
import re
import urllib.request
from pathlib import Path

SRC = "https://raw.githubusercontent.com/hathimazman/drhathim.com/main/cv/cv.json"
README = Path(__file__).resolve().parent.parent / "README.md"
ME = ["Ahmad Azman, A. H.", "Azman, A. H. A.", "Ahmad Hathim, A. A.", "Azman, A. A."]


def md(s):
    return str(s).replace("|", "\\|")


def authors(a):
    a = md(a)
    for n in ME:
        a = a.replace(n, f"**{n}**")
    return a


def papers(cv):
    rows = ["| Year | Paper |", "|:--:|:--|"]
    for p in cv["publications"]:
        title = f"**[{md(p['title'])}]({p['url']})**" if p.get("url") else f"**{md(p['title'])}**"
        rows.append(f"| `{p['year']}` | {title}<br><sub>{authors(p['authors'])} *{md(p['venue'])}*, {md(p['details'])}</sub> |")
    return "\n".join(rows)


def awards(cv):
    rows = ["| Year | Award | For |", "|:--:|:--|:--|"]
    for a in cv["awards"]:
        when = f"{a.get('month', '')} {a['year']}".strip()
        rows.append(f"| `{when}` | 🏆 **{md(a['award'])}** | {md(a['work'])} |")
    return "\n".join(rows)


def put(text, key, body):
    pat = re.compile(rf"(<!-- cv:{key}:start -->)(.*?)(<!-- cv:{key}:end -->)", re.S)
    if not pat.search(text):
        raise SystemExit(f"marker cv:{key} missing from README")
    return pat.sub(lambda m: f"{m.group(1)}\n{body}\n{m.group(3)}", text)


def main():
    import sys
    if len(sys.argv) > 1:  # optional local path to cv.json
        cv = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    else:
        req = urllib.request.Request(SRC, headers={"User-Agent": "profile-readme-sync"})
        cv = json.load(urllib.request.urlopen(req, timeout=30))
    t = README.read_text(encoding="utf-8")
    t = put(t, "papers", papers(cv))
    t = put(t, "awards", awards(cv))
    README.write_text(t, encoding="utf-8")
    print(f"README synced: {len(cv['publications'])} papers, {len(cv['awards'])} awards")


if __name__ == "__main__":
    main()

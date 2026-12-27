#!/usr/bin/env python3
"""Build the live desk (docs/index.html) from data/opportunities.json. Standard library only."""
import datetime as dt
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[1]


def main():
    data = json.loads((ROOT / "data/opportunities.json").read_text(encoding="utf-8"))
    excluded = json.loads((ROOT / "data/excluded.json").read_text(encoding="utf-8"))
    ids = [d["id"] for d in data]
    assert len(ids) == len(set(ids)), "duplicate ids in data/opportunities.json"
    for d in data:
        for k in ("id", "name", "short", "region", "country", "funding", "english", "fee", "bd", "second", "fit", "verify", "degree", "prof"):
            assert k in d, f"{d.get('id')} is missing '{k}'"
    auto_path = ROOT / "data/auto.json"      # written by finder.py; never edit it by hand
    auto = json.loads(auto_path.read_text(encoding="utf-8")) if auto_path.exists() else []
    det_path = ROOT / "data/details.json"     # overview and course names, also from finder.py
    det = json.loads(det_path.read_text(encoding="utf-8")) if det_path.exists() else {}
    def merge(d):       # names entered by hand always win over what the robot collected
        x = det.get(d["id"])
        if not x:
            return d
        own = bool(d.get("courses"))
        return {**d, "about": d.get("about") or x["about"], "courses": d["courses"] if own else x["courses"], "curriculum": d.get("curriculum") or x["url"], "robot": not own}
    full = [merge(d) for d in data + auto]
    checked = max((d.get("verify", {}).get("checked") or "") for d in data)
    built = dt.date.fromisoformat(checked).strftime("%-d %b %Y") if checked else "recently"
    enc = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (ROOT / "site/desk_template.html").read_text(encoding="utf-8")
    page = page.replace("/*__DATA__*/[]", enc(full)).replace("/*__EXCLUDED__*/[]", enc(excluded)).replace("/*__BUILT__*/", built).replace("/*__PROFS__*/[]", enc(json.loads((ROOT / "data/professors.json").read_text(encoding="utf-8")) if (ROOT / "data/professors.json").exists() else []))
    # keep the feed's records in step with the list, so new entries reach every copy of the desk within minutes
    feed_path = ROOT / "data/feed.json"
    if feed_path.exists():
        feed = json.loads(feed_path.read_text(encoding="utf-8"))
        if feed.get("records") != full:
            feed["records"] = full
            feed_path.write_text(json.dumps(feed, ensure_ascii=False, indent=1), encoding="utf-8")
    # GitHub Pages may serve either the top folder or docs/ – publish the desk in both
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    for folder in (ROOT, docs):
        (folder / "index.html").write_text(page, encoding="utf-8")
        (folder / ".nojekyll").write_text("")
        if feed_path.exists():
            shutil.copyfile(feed_path, folder / "feed.json")
    print(f"built index.html and docs/index.html: {len(data)} opportunities, data checked {built}")


if __name__ == "__main__":
    main()

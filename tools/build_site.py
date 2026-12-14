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
        for k in ("id", "name", "short", "region", "country", "funding", "english", "fee", "bd", "second", "fit", "verify"):
            assert k in d, f"{d.get('id')} is missing '{k}'"
    checked = max((d.get("verify", {}).get("checked") or "") for d in data)
    built = dt.date.fromisoformat(checked).strftime("%-d %b %Y") if checked else "recently"
    enc = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (ROOT / "site/desk_template.html").read_text(encoding="utf-8")
    page = page.replace("/*__DATA__*/[]", enc(data)).replace("/*__EXCLUDED__*/[]", enc(excluded)).replace("/*__BUILT__*/", built)
    # keep the feed's records in step with the list, so new entries reach every copy of the desk within minutes
    feed_path = ROOT / "data/feed.json"
    if feed_path.exists():
        feed = json.loads(feed_path.read_text(encoding="utf-8"))
        if feed.get("records") != data:
            feed["records"] = data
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

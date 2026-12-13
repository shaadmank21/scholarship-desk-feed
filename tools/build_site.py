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
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    (docs / "index.html").write_text(page, encoding="utf-8")
    (docs / ".nojekyll").write_text("")
    if (ROOT / "data/feed.json").exists():
        shutil.copyfile(ROOT / "data/feed.json", docs / "feed.json")
    print(f"built docs/index.html: {len(data)} opportunities, data checked {built}")


if __name__ == "__main__":
    main()

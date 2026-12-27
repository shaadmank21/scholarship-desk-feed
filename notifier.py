#!/usr/bin/env python3
"""Scholarship Desk notifier.

Runs every 3 hours (GitHub Actions; at most one email a day) and:
  1. emails deadline reminders for your opportunities (30/14/7/3/1/0 days before by default),
  2. searches RSS feeds for NEW fully funded master's and PhD leads that match your fields,
  3. watches official pages and tells you when one changes (re-check the deadline!),
  4. checks every apply/official link once a week and flags links that stopped working,
  5. writes data/feed.json, which your Scholarship Desk HTML reads when online.

Standard library only. Run locally with:  python notifier.py --dry-run
"""
import datetime as dt
import hashlib
import html
import json
import os
import re
import smtplib
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import finder

ROOT = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
DATA_PATH = os.path.join(ROOT, "data", "opportunities.json")
FEED_PATH = os.path.join(ROOT, "data", "feed.json")
AUTO_PATH = os.path.join(ROOT, "data", "auto.json")
DETAILS_PATH = os.path.join(ROOT, "data", "details.json")
PROFS_PATH = os.path.join(ROOT, "data", "professors.json")
STATE_PATH = os.path.join(ROOT, "state", "state.json")
DRY = "--dry-run" in sys.argv or not (os.environ.get("GMAIL_USER") and os.environ.get("GMAIL_APP_PASSWORD"))
UA = {"User-Agent": "Mozilla/5.0 (ScholarshipDeskNotifier; personal use)"}

# Bangladesh time (UTC+6) decides what "today" is.
TODAY = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=6)).date()


def log(*a):
    print("[notifier]", *a, flush=True)


def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def fetch(url, timeout=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read(3_000_000)
        enc = r.headers.get_content_charset() or "utf-8"
    return raw.decode(enc, errors="replace")


def strip_html(text):
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------- 1. reminders
def tracked(data):
    ids = set(CFG.get("track_ids") or [])
    if ids:
        return [d for d in data if d["id"] in ids]
    return [d for d in data if d.get("fit", {}).get("score", 0) >= CFG.get("min_fit", 75)
            and d.get("funding", {}).get("level") in ("Full", "Full (low stipend)")]


def deadlines(data):
    hits, upcoming = [], []
    days_list = set(CFG.get("remind_days", [30, 14, 7, 3, 1, 0]))
    for d in tracked(data):
        if not d.get("deadline"):
            continue
        dl = dt.date.fromisoformat(d["deadline"])
        left = (dl - TODAY).days
        if left < 0:
            continue
        row = {"name": d.get("short") or d["name"], "deadline": d["deadline"], "left": left,
               "apply": d.get("apply") or d.get("official") or "", "expected": d.get("dateStatus") == "expected"}
        if left in days_list:
            hits.append(row)
        if left <= CFG.get("digest_window_days", 45):
            upcoming.append(row)
    return sorted(hits, key=lambda r: r["left"]), sorted(upcoming, key=lambda r: r["left"])


# ---------------------------------------------------------------- 2. new leads
def relevant_title(title):
    """Your fields must appear in the headline itself, and off-topic subjects are dropped."""
    t = re.sub(r"\s+[-|–]\s+[^-|–]{2,60}$", "", title).lower()  # drop " - Publisher" from news headlines
    k = CFG["keywords"]
    return any(w in t for w in k["field"]) and not any(w in t for w in k.get("exclude_topics", []))


def matches(title, desc=""):
    t = (title + " " + desc).lower()
    k = CFG["keywords"]
    return (relevant_title(title) and any(w in t for w in k["funding"])
            and any(w in t for w in k["level"]) and not any(w in t for w in k["exclude"]))


def loose_feed(text):
    """For feeds with broken XML: read each item with patterns instead."""
    part = lambda tag, block: re.sub(r"^\s*<!\[CDATA\[|\]\]>\s*$", "", (re.search(rf"(?is)<{tag}\b[^>]*>(.*?)</{tag}>", block) or [0, ""])[1])
    return [{"title": strip_html(part("title", b)), "url": strip_html(part("link", b)), "desc": strip_html(html.unescape(part("description", b)))[:400]}
            for b in re.findall(r"(?is)<item\b.*?</item>", text)]


def parse_feed(xml_text):
    items = []
    xml_text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", xml_text)
    xml_text = re.sub(r"&(?!amp;|lt;|gt;|quot;|apos;|#)\w+;", lambda m: html.unescape(m.group(0)).replace("&", "&amp;"), xml_text)  # e.g. &nbsp;
    try:
        root = ET.fromstring(re.sub(r"&(?!#?\w+;)", "&amp;", xml_text).encode("utf-8", errors="replace"))
    except ET.ParseError:
        return loose_feed(xml_text)
    for it in root.iter():
        tag = it.tag.split("}")[-1]
        if tag not in ("item", "entry"):
            continue
        get = lambda name: next((c for c in it if c.tag.split("}")[-1] == name), None)
        title = (get("title").text or "") if get("title") is not None else ""
        link_el = get("link")
        link = ""
        if link_el is not None:
            link = link_el.text or link_el.attrib.get("href", "")
        desc_el = get("description") if get("description") is not None else get("summary")
        desc = strip_html(desc_el.text or "") if desc_el is not None else ""
        items.append({"title": strip_html(title), "url": link.strip(), "desc": desc[:400]})
    return items


def find_leads(state, known_urls):
    seen = set(state.setdefault("seen_leads", []))
    new = []
    for src in CFG.get("rss_feeds", []):
        try:
            items = parse_feed(fetch(src))
        except Exception as e:  # network/parse errors never stop the run
            log("feed failed:", src, "-", e)
            continue
        host = urllib.parse.urlparse(src).netloc
        for it in items:
            if not it["url"] or it["url"] in seen or it["url"] in known_urls:
                continue
            seen.add(it["url"])
            if matches(it["title"], it["desc"]):
                new.append({"id": hashlib.sha1(it["url"].encode()).hexdigest()[:12], "title": it["title"],
                            "url": it["url"], "source": host, "found": TODAY.isoformat(),
                            "degree": "PhD" if re.search(r"(?i)\bph\.?d|doctora", it["title"]) else "MS", "snippet": it["desc"][:240]})
    state["seen_leads"] = list(seen)[-5000:]
    log(f"{len(new)} new leads")
    return new


# ---------------------------------------------------------------- 3. page watch
DATE_HINT = re.compile(r"(?i)(deadline|apply by|closes?|application period|until)[^.]{0,90}")


def watch_pages(data, state):
    hashes = state.setdefault("page_hashes", {})
    changed = []
    pages = [d for d in tracked(data) if d.get("official")][: CFG.get("max_pages", 40)]
    for d in pages:
        url = d["official"]
        try:
            text = strip_html(fetch(url))
        except Exception as e:
            log("page failed:", url, "-", e)
            continue
        h = hashlib.sha256(text.encode()).hexdigest()
        if url in hashes and hashes[url] != h:
            m = DATE_HINT.search(text)
            changed.append({"name": d.get("short") or d["name"], "url": url, "hint": m.group(0) if m else ""})
        hashes[url] = h
    log(f"{len(changed)} official pages changed")
    return changed


# ---------------------------------------------------------------- 4. link health
BLOCKED = {401, 403, 405, 406, 429, 451, 503, 999}  # bot walls: not proof the page is gone
BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
           "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}


def base_domain(host):
    parts = (host or "").lower().split(".")
    if len(parts) >= 3 and parts[-2] in ("ac", "co", "go", "or", "edu", "gov", "com", "org", "re", "ne"):
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def probe(url, timeout=20):
    """Return (status, final_url, note). status: ok | bad | unknown."""
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, headers=BROWSER, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                final = r.geturl()
                if base_domain(urllib.parse.urlparse(final).netloc) != base_domain(urllib.parse.urlparse(url).netloc):
                    return "bad", final, "redirects to another website: " + urllib.parse.urlparse(final).netloc
                return "ok", final, str(r.status)
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (400, 403, 404, 405, 501):
                continue  # many servers refuse HEAD; retry with GET
            if e.code in (404, 410):
                return "bad", url, f"page not found ({e.code})"
            if e.code in BLOCKED:
                return "unknown", url, f"site blocks automated checks ({e.code})"
            return ("bad" if e.code >= 500 else "unknown"), url, f"HTTP {e.code}"
        except Exception as e:  # DNS failure, refused, timeout, TLS
            msg = str(getattr(e, "reason", e))
            if method == "HEAD":
                continue
            if re.search(r"(?i)name or service|getaddrinfo|nodename|no address", msg):
                host = urllib.parse.urlparse(url).netloc.lower()
                if any(host.endswith(t) for t in CFG.get("regional_domains", [])):
                    return "unknown", url, "regional site not reachable from GitHub's servers"
                return "bad", url, "website address no longer exists"
            return "unknown", url, msg[:80]
    return "unknown", url, "no answer"


def check_links(data, state):
    """Weekly (or with --check-links). A link is flagged only after failing on two runs in a row."""
    last = state.get("links_checked")
    due = "--check-links" in sys.argv or not last or (TODAY - dt.date.fromisoformat(last)).days >= CFG.get("link_check_days", 7)
    status = state.setdefault("link_status", {})
    if not due:
        return status, []
    fails = state.setdefault("link_fails", {})
    newly_bad = []
    ignore = set(CFG.get("link_ignore_ids", []))
    for d in data:
        if d["id"] in ignore:
            continue
        for kind in ("apply", "official"):
            url = d.get(kind)
            if not url:
                continue
            key = f"{d['id']}|{kind}"
            st, final, note = probe(url)
            if st == "bad":
                fails[key] = fails.get(key, 0) + 1
            elif st == "ok":
                fails.pop(key, None)
            if fails.get(key, 0) >= 2 and not status.get(d["id"], {}).get("bad"):
                newly_bad.append({"name": d.get("short") or d["name"], "url": url, "hint": f"{kind} link: {note}"})
            rec = status.setdefault(d["id"], {})
            rec[kind] = {"status": st, "note": note}
            rec["bad"] = any(fails.get(f"{d['id']}|{k}", 0) >= 2 for k in ("apply", "official"))
            rec["checked"] = TODAY.isoformat()
    state["links_checked"] = TODAY.isoformat()
    log(f"links checked; {sum(1 for v in status.values() if v.get('bad'))} broken, {len(newly_bad)} newly broken")
    return status, newly_bad


# ---------------------------------------------------------------- top picks + new entries
SITE = "https://shaadmank21.github.io/scholarship-desk-feed/"


def eligible(d):
    f, fee, e = d.get("funding", {}), d.get("fee", {}), d.get("english", {})
    if f.get("level") not in ("Full", "Full (low stipend)"):
        return False
    if fee.get("free") is False and (fee.get("usd") is None or fee["usd"] > 100):
        return False
    if e.get("ielts") and e["ielts"] > 7 and not e.get("moi"):
        return False
    return not d.get("deadline") or dt.date.fromisoformat(d["deadline"]) >= TODAY


def stipend_text(d):
    s = d.get("funding", {}).get("stip") or {}
    if s.get("amt"):
        return f"{s['cur']} {s['amt']:,} a {s.get('per', 'month')}"
    return s.get("note") or "Stipend included"


def card(d, label=""):
    dl = d.get("deadline")
    left = (dt.date.fromisoformat(dl) - TODAY).days if dl else None
    when = f"{dt.date.fromisoformat(dl):%d %b %Y} ({left} days)" if dl else "Date not announced"
    warn = ""
    if d.get("fee", {}).get("free") is False:
        warn = f" · fee ≈ USD {d['fee'].get('usd', '?')}"
    if (d.get("english", {}).get("ielts") or 0) > 6.5 and not d.get("english", {}).get("moi"):
        warn += " · needs IELTS 7.0"
    return (f"<div style='border:1px solid #DCE4DE;border-radius:12px;padding:12px 14px;margin:8px 0'>"
            f"{('<div style="font-size:12px;color:#9a6a00;font-weight:700">' + label + '</div>') if label else ''}"
            f"<div style='font-size:16px;font-weight:700;color:#13241B'>{html.escape(d.get('short') or d['name'])}</div>"
            f"<div style='color:#5C6B63;font-size:13px'>{html.escape(d.get('country', ''))} · {html.escape(stipend_text(d))}"
            f" · profile fit {d.get('fit', {}).get('score', '?')}/100{html.escape(warn)}</div>"
            f"<div style='font-size:13px;margin-top:4px'>Deadline: <b>{when}</b></div>"
            f"<a href='{html.escape(d.get('apply') or d.get('official') or SITE)}' style='display:inline-block;margin-top:8px;background:#1E6B4E;color:#fff;"
            f"padding:7px 12px;border-radius:8px;text-decoration:none;font-weight:600'>Open application</a></div>")


def top_picks(data, n=5):
    pool = [d for d in data if eligible(d)]
    soon = [d for d in pool if d.get("deadline") and (dt.date.fromisoformat(d["deadline"]) - TODAY).days <= 120]
    rank = lambda d: (-(d.get("fit", {}).get("score") or 0), d.get("deadline") or "9999")
    return sorted(soon or pool, key=rank)[:n]


def new_entries(data, state):
    known = set(state.get("known_ids", []))
    ids = [d["id"] for d in data]
    state["known_ids"] = ids
    if not known:          # first run: remember the list, announce nothing
        return []
    return [d for d in data if d["id"] not in known and eligible(d)]


# ---------------------------------------------------------------- 5. email
def email_html(hits, upcoming, leads, changed, broken=(), picks=(), added=(), found=()):
    def rows(items, cols):
        return "".join("<tr>" + "".join(f"<td style='padding:6px 10px;border-bottom:1px solid #e5e7eb'>{c(i)}</td>" for c in cols) + "</tr>" for i in items)
    link = lambda u, t: f"<a href='{html.escape(u)}'>{html.escape(t)}</a>" if u else html.escape(t)
    parts = [f"<h2 style='font-family:system-ui,Segoe UI,sans-serif;color:#13241B'>Scholarship Desk – {TODAY:%d %b %Y}</h2>",
             f"<p style='color:#5C6B63'>Open your desk: <a href='{SITE}'>{SITE}</a></p>"]
    if added:
        parts.append(f"<h3>🎉 New fully funded matches added ({len(added)})</h3>" + "".join(card(d, "NEW") for d in added))
    if found:
        parts.append(f"<h3>New matches found automatically ({len(found)})</h3><p style='color:#5C6B63'>Not checked by a person yet. Read the advert and confirm the funding first.</p>" + "".join(card(d, {"Both": "MASTER'S OR PHD", "MS": "MASTER'S"}.get(d["degree"], "PHD") + " · " + "; ".join(d["fit"]["why"][:2])) for d in found))
    if picks:
        parts.append("<h3>⭐ Your best fully funded opportunities right now</h3>" + "".join(card(d) for d in picks))
    if hits:
        parts.append("<h3>⏰ Reminders today</h3><table>" + rows(hits, [lambda r: f"<b>{r['left']} days</b>", lambda r: link(r['apply'], r['name']), lambda r: r['deadline'] + (" (expected)" if r['expected'] else "")]) + "</table>")
    if changed:
        parts.append("<h3>🔄 Official pages changed – re-check deadline/rules</h3><table>" + rows(changed, [lambda r: link(r['url'], r['name']), lambda r: html.escape(r['hint'])]) + "</table>")
    if broken:
        parts.append("<h3>Links that stopped working – search the official site instead</h3><table>" + rows(broken, [lambda r: link(r['url'], r['name']), lambda r: html.escape(r['hint'])]) + "</table>")
    if leads:
        parts.append(f"<h3>🆕 {len(leads)} new leads (unverified)</h3><table>" + rows(leads[:25], [lambda r: link(r['url'], r['title']), lambda r: html.escape(r['source'])]) + "</table>")
    if upcoming:
        parts.append("<h3>📅 Next deadlines</h3><table>" + rows(upcoming, [lambda r: f"{r['left']} d", lambda r: link(r['apply'], r['name']), lambda r: r['deadline']]) + "</table>")
    parts.append("<p style='color:#6b7280'>Open your Scholarship Desk and press Sync to pull these updates. Always confirm on the official page before applying.</p>")
    return "<div style='font-family:system-ui,Segoe UI,sans-serif;font-size:14px'>" + "".join(parts) + "</div>"


def send(subject, body_html):
    to = os.environ.get("EMAIL_TO") or CFG.get("email_to", "")
    if DRY:
        out = os.path.join(ROOT, "state", "last_email.html")
        open(out, "w", encoding="utf-8").write(body_html)
        if os.environ.get("GITHUB_ACTIONS"):   # no Gmail password saved: let GitHub send the email instead
            text = re.sub(r"(?is)<a [^>]*href=['\"]([^'\"]+)[^>]*>(.*?)</a>", r"[\2](\1)", body_html)
            text = re.sub(r"(?i)<h[23][^>]*>", "\n\n### ", text)
            text = re.sub(r"(?i)</?(div|p|tr|table|h2|h3)[^>]*>", "\n", text)
            text = html.unescape(re.sub(r"<[^>]+>", " ", text))
            text = re.sub(r"\n\s*\n+", "\n\n", re.sub(r"[ \t]+", " ", text)).strip()
            open(os.path.join(ROOT, "state", "notify.md"), "w", encoding="utf-8").write(f"@{CFG.get('github_user', 'shaadmank21')} **{subject}**\n\n{text}"[:60000])
        log(f"DRY RUN – email for {to or '(no address)'} saved to state/last_email.html: {subject}")
        return
    msg = MIMEMultipart("alternative")
    msg["Subject"], msg["From"], msg["To"] = subject, os.environ["GMAIL_USER"], to
    msg.attach(MIMEText(strip_html(body_html), "plain", "utf-8"))
    msg.attach(MIMEText(body_html, "html", "utf-8"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ssl.create_default_context()) as s:
        s.login(os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"])
        s.sendmail(os.environ["GMAIL_USER"], [to], msg.as_string())
    log("email sent to", to)


# ---------------------------------------------------------------- main
def main():
    data = load_json(DATA_PATH, [])
    state = load_json(STATE_PATH, {})
    known = {d.get("apply") for d in data} | {d.get("official") for d in data}
    hits, upcoming = deadlines(data)
    leads = find_leads(state, known)
    changed = watch_pages(data, state)
    link_status, broken = check_links(data, state)
    added = new_entries(data, state)
    picks = top_picks(data)
    auto, auto_new, sources, details = finder.run(CFG, state, data, load_json(AUTO_PATH, []), load_json(DETAILS_PATH, {}), TODAY, fetch, parse_feed, log)
    json.dump(auto, open(AUTO_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(details, open(DETAILS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    profs = finder.professors(state, load_json(PROFS_PATH, []), TODAY, fetch, log)
    json.dump(profs, open(PROFS_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    old = load_json(FEED_PATH, {}).get("candidates", [])
    cands = [c for c in (leads + old) if relevant_title(c.get("title", ""))][: CFG.get("keep_leads", 150)]
    feed = {"generated": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ"), "records": data + auto, "sources": sources,
            "candidates": cands, "changed_pages": changed,
            "link_status": {k: {"bad": v.get("bad", False), "checked": v.get("checked", "")} for k, v in link_status.items()}}
    json.dump(feed, open(FEED_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # news found between emails is kept, so the page can update often while the email stays once a day
    pend = state.setdefault("pending", {"leads": [], "changed": [], "broken": [], "added": [], "auto": []})
    pend["auto"] = pend.get("auto", []) + [d["id"] for d in auto_new]
    pend["leads"] += leads
    pend["changed"] += [c for c in changed if c["url"] not in {x["url"] for x in pend["changed"]}]
    pend["broken"] += broken
    pend["added"] += [d["id"] for d in added]
    hour = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=6)).hour
    forced = "--force-email" in sys.argv
    awake, daily = hour >= CFG.get("email_hour", 8), state.get("last_email") != TODAY.isoformat()
    fresh = bool(pend["added"] or pend["auto"])   # a new match is emailed on the same run; everything else once a day
    if forced or (awake and (daily or fresh)):
        leads, changed, broken = pend["leads"], pend["changed"], pend["broken"]
        added = [d for d in data if d["id"] in set(pend["added"]) and eligible(d)]
        found = [d for d in auto if d["id"] in set(pend["auto"])]
        if not (daily or forced):
            hits, upcoming, picks = [], [], []
        digest_day = daily and TODAY.weekday() == CFG.get("digest_weekday", 0)  # 0 = Monday
        if added or found or hits or leads or changed or broken or digest_day or forced:
            bits = [f"{len(found)} new match(es) found" if found else "", f"{len(added)} new fully funded match(es)" if added else "", f"{len(hits)} reminder(s)" if hits else "", f"{len(leads)} new lead(s)" if leads else "",
                    f"{len(changed)} page change(s)" if changed else "", f"{len(broken)} broken link(s)" if broken else ""]
            subj = "Scholarships: " + (", ".join(b for b in bits if b) or "weekly summary")
            send(subj, email_html(hits, upcoming, leads, changed, broken, picks, added, found))
        state["last_email"] = TODAY.isoformat()
        state["pending"] = {"leads": [], "changed": [], "broken": [], "added": [], "auto": []}
    else:
        log("email already handled today, or before the email hour")
    state["last_run"] = TODAY.isoformat()
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    json.dump(state, open(STATE_PATH, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()

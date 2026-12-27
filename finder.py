#!/usr/bin/env python3
"""Automatic finder: reads job and scholarship sites, keeps only openings that match Shadman's profile.

Runs inside notifier.py on GitHub's servers every 3 hours. No AI service is used. Every result is marked
"Found automatically" because no person has checked it. Standard library only.
"""
import datetime as dt
import email
import hashlib
import html
import imaplib
import json
import os
import re
import time
import urllib.parse
import urllib.robotparser

LEVEL = "Candidate (found automatically)"
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}

# (points in the headline, points in the text, pattern, field shown on the desk, reason)
TOPICS = [
    (38, 18, r"valori[sz]|by-?products?|side[- ]streams?|upcycl|press cakes?|agri-?food waste|food waste", "Bioeconomy", "By-product valorisation, the topic of your MS thesis"),
    (38, 16, r"food (process|preserv|tech|engineer|scien|chem|formulation|structur|material|innovat|analy)\w*", "Food", "Food processing and food science, your MS field"),
    (36, 16, r"functional food|bioactive|nutraceutical|dietary fib|polyphenol|phytochemical|antioxidant", "Food", "Functional foods and bioactive compounds, like your thesis"),
    (36, 16, r"analytical chem|mass spectromet|lc[-/ ]?(ms|hrms)|gc[-/ ]?ms|chromatograph|chemometric|metabolomic|foodomic|flavou?r|ft-?ir|(?:infrared|raman|nir|food) spectroscop", "Analytical", "Uses analytical methods you already know (LC-MS, GC-MS, FTIR, chemometrics)"),
    (28, 12, r"food safety|food quality|mycotoxin|contaminant|adulterat|authenticity", "Food safety", "Food safety and quality analysis"),
    (38, 14, r"protein (extract|fraction|ingredient)\w*|plant[- ](based|protein)|alternative protein", "Biotech", "Protein extraction and ingredients, close to your lab work"),
    (26, 12, r"ferment|enzym|ultraso|extraction", "Biotech", "Extraction, enzymes or fermentation, close to your lab work"),
    (24, 10, r"\bnutrition|\bdairy|beverage|\bcereal", "Nutrition", "Nutrition and food products"),
    (14, 10, r"machine learning|artificial intelligence|\bai\b|data[- ]driven|predictive model", "AI/Data", "Uses machine learning, which you apply in Python"),
    (14, 5, r"\bchemistry|\bagri|\bbiotech|bioeconom|\bhorticult|\bcrop|\bfood", "Agriculture", "Related to your chemistry and food background"),
]
NOT_STUDENT = r"post-?doc|professor|lecturer|technician|bachelor|undergraduate|internship|research (assistant|associate|fellow)\b(?!.*(ph\.?d|doctora))|faculty position"
OFF_TOPIC = r"cancer|tumou?r|neuro|clinical trial|surg|quantum|astro|battery|semiconductor|cyber|\blaw\b|histor|philosoph|linguist|migration|tourism|marketing|finance|geopolit|robot|aerospace|nuclear"
CLOSED_TO_HIM = r"home (students?|fees?|applicants?) only|uk (students?|residents?|nationals?|applicants?) only|only open to (uk|home|eu|eea|us) |(us|u\.s\.) citizens? (only|and permanent)|must be (a )?(us|u\.s\.|uk|eu|canadian|australian) citizen|self-?funded"
UK_FEES = r"(?:home|uk|uk/\w+|uk/republic of ireland|uk/roi)\W{0,3}(?:level |rate )?(?:tuition )?(?:fees?|rate|level)\b|(?:uk|home) (?:students|applicants|candidates)(?! ?(?:,|and|&) ?(?:eu|international|overseas))|cover the difference|difference between"
OPEN_WORLD = r"international (?:students|applicants|candidates)|overseas (?:students|applicants|candidates)|(?:all|any) nationalit|worldwide|all over the world"
FUNDED = r"fully[- ]funded|full funding|salar(y|ied)|stipend|scholarship|fellowship|assistantship|studentship|tv-?l|\be ?13\b|cao|gross (per|a|/) ?month|employment contract|paid position|tuition waiver|erasmus mundus|marie sk"
COUNTRIES = {  # name patterns -> (country, region, flag)
    r"netherlands|wageningen|dutch|eindhoven|delft|groningen|maastricht": ("Netherlands", "Europe", "NL"), r"denmark|danish|copenhagen|aarhus|\bdtu\b|aalborg": ("Denmark", "Europe", "DK"),
    r"sweden|swedish|lund\b|uppsala|stockholm|gothenburg|chalmers|\bslu\b|\bkth\b": ("Sweden", "Europe", "SE"), r"norway|norwegian|\bnmbu\b|\bntnu\b|oslo|bergen": ("Norway", "Europe", "NO"),
    r"finland|finnish|helsinki|turku|aalto|oulu": ("Finland", "Europe", "FI"), r"germany|german\b|munich|hohenheim|berlin|bonn|dresden|max planck|fraunhofer": ("Germany", "Europe", "DE"),
    r"austria|vienna|\bboku\b|graz": ("Austria", "Europe", "AT"), r"switzerland|swiss|zurich|\beth\b|epfl": ("Switzerland", "Europe", "CH"), r"belgium|leuven|ghent|louvain|brussels|li[eè]ge": ("Belgium", "Europe", "BE"),
    r"ireland|dublin|university college cork|teagasc|galway": ("Ireland", "Europe", "IE"), r"france|french|paris|montpellier|inrae|dijon": ("France", "Europe", "FR"), r"spain|spanish|madrid|barcelona|valencia|csic": ("Spain", "Europe", "ES"),
    r"portugal|porto\b|lisbon|braga": ("Portugal", "Europe", "PT"), r"ital(y|ian)|milan|bologna|padova|udine|turin|parma": ("Italy", "Europe", "IT"), r"hungar(y|ian)|budapest|debrecen|szeged": ("Hungary", "Europe", "HU"),
    r"czech|prague|brno": ("Czechia", "Europe", "CZ"), r"poland|warsaw|krakow|wroc": ("Poland", "Europe", "PL"), r"estonia|tartu": ("Estonia", "Europe", "EE"), r"greece|athens|thessaloniki": ("Greece", "Europe", "GR"),
    r"united kingdom|\buk\b|england|scotland|wales|university of reading|nottingham|leeds|belfast|cranfield": ("United Kingdom", "Europe", "GB"),
    r"united states|\busa\b|\bu\.s\.|purdue|cornell|texas|california|florida|minnesota|wisconsin|iowa|ohio|penn state|nebraska|hawai": ("United States", "USA", "US"),
    r"canada|canadian|alberta|mcgill|guelph|manitoba|saskatchewan|laval|dalhousie|toronto|british columbia": ("Canada", "Canada", "CA"),
    r"korea|seoul|kaist|\bust\b": ("South Korea", "South Korea", "KR"), r"japan|tokyo|kyoto|osaka|hokkaido|kyushu": ("Japan", "Japan", "JP"), r"saudi|kaust|kfupm|riyadh|jeddah": ("Saudi Arabia", "Saudi Arabia", "SA"),
    r"t[uü]rki?ye|turkey|istanbul|ankara": ("Türkiye", "Türkiye", "TR"),
}
OUTSIDE = r"china|chinese|australia|tasmania|new zealand|malaysia|singapore|hong kong|taiwan|india\b|pakistan|russia|south africa|brazil|qatar|emirates|thailand|indonesia|israel|iran"
TLD = {"nl": "netherlands", "dk": "denmark", "se": "sweden", "no": "norway", "fi": "finland", "de": "germany", "at": "austria", "ch": "switzerland", "be": "belgium", "ie": "ireland", "fr": "france", "es": "spain", "pt": "portugal",
       "it": "italy", "hu": "hungary", "cz": "czech", "pl": "poland", "ee": "estonia", "gr": "greece", "uk": "united kingdom", "ca": "canada", "kr": "korea", "jp": "japan", "sa": "saudi"}
OFF_FIELD = r"biodivers|governance|landscape|policy|policies|drought|climate|ecolog|livestock|animal|veterinar|\bsoil|forest|decision[- ]making|breeding|gender|econom(?:ic|y)|urban|water management|robot|langlands|rare earth|metallurg|lithium|(?:enzyme|protein|molecular) design|synthetic biology"
STOP = set("phd position positions in at the of a an and for on with fully funded doctoral student researcher candidate university research from to by project scholarship fellowship master masters ms msc new open food science".split())


def clean(text):
    text = re.sub(r"(?is)<(script|style|noscript).*?</\1>", " ", text or "")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"(?s)<[^>]+>", " ", text))).strip()


def main_part(page):
    """The advert itself, without menus, sidebars and page footers."""
    page = re.sub(r"(?is)<(script|style|noscript|nav|footer|aside|select|svg)\b.*?</\1>", " ", page or "")
    for tag in ("article", "main"):
        m = re.search(rf"(?is)<{tag}\b.*</{tag}>", page)
        if m and len(clean(m.group(0))) > 700:
            return m.group(0)
    return page


def words(text):
    return {w for w in re.findall(r"[a-zà-ÿ]{3,}", text.lower()) if w not in STOP}


def same(a, b):
    a, b = words(a), words(b)
    shared = len(a & b)
    return shared >= 2 and shared / max(1, min(len(a), len(b))) >= 0.7


def dates(text):
    out = []
    for m in re.finditer(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})|(\d{1,2})(?:st|nd|rd|th)?[ .\-]*([A-Za-z]{3,9})\.?,?[ .\-]*(\d{4})|([A-Za-z]{3,9})\.? (\d{1,2})(?:st|nd|rd|th)?,? (\d{4})|(\d{1,2})[./-](\d{1,2})[./-](\d{4}|\d{2})\b", text):
        g = m.groups()
        try:
            if g[0]:
                d = dt.date(int(g[0]), int(g[1]), int(g[2]))
            elif g[3]:
                d = dt.date(int(g[5]), MONTHS[g[4][:3].lower()], int(g[3]))
            elif g[6]:
                d = dt.date(int(g[8]), MONTHS[g[6][:3].lower()], int(g[7]))
            else:
                d = dt.date(int(g[11]) + (2000 if len(g[11]) == 2 else 0), int(g[10]), int(g[9]))
            out.append(d)
        except (ValueError, KeyError):
            continue
    return out


CLOSED = r"(?i)(?:position|vacancy|job|call|advert|listing|applications?)(?: is| are| has| have)?(?: now| been)* (?:closed|expired|filled)|no longer (?:available|accepting|open)|deadline (?:has )?passed"


def deadline(text, today):
    """Return (iso date or None, expired). The first date after a deadline word is the deadline."""
    for m in re.finditer(r"(?i)deadline|clos(?:es?|ing)\b|apply (?:by|before|until)|applications? (?:due|by|until)|last (?:date|day|application)|submitted (?:by|no later than)|expires|valid until", text):
        near = dates(text[m.end():m.end() + 70])[:1]
        if near and (near[0] - today).days < 500:
            return (near[0].isoformat(), False) if near[0] >= today else (None, True)
    return None, bool(re.search(CLOSED, text[:6000]))


def where(title, url, text):
    host = urllib.parse.urlparse(url).netloc.lower()
    for part in (title, TLD.get(host.rsplit(".", 1)[-1], ""), text[:1500]):
        hits = [(m.start(), c) for p, c in COUNTRIES.items() for m in [re.search(rf"\b(?:{p})(?![a-z]{{3}})", part.lower())] if m]
        out = re.search(rf"\b(?:{OUTSIDE})", part.lower())
        if hits and (not out or min(hits)[0] <= out.start()):
            return min(hits)[1]
        if out:
            return None
    return None


def score(title, text):
    t, b = title.lower(), text.lower()[:16000]
    if re.search(OFF_FIELD, t) and not any(re.search(p, t) for h, _, p, _, _ in TOPICS if h >= 36):
        return 0, [], ["Food"]
    total, why, fields, in_title = 34, [], [], bool(re.search(r"\bfood|\bchemistry|\bbiotech", t))
    for head, body, pat, field, reason in TOPICS:
        if re.search(pat, t):
            pts, in_title = head, in_title or head >= 24
        elif len(re.findall(pat, b)) >= 2:
            pts = body
        else:
            continue
        total += pts
        if reason not in why:
            why.append((pts, reason))
        if field not in fields:
            fields.append(field)
    why = [r for _, r in sorted(why, key=lambda x: -x[0])][:3]
    return (min(97, total) if in_title else 0), why, fields[:3] or ["Food"]


def degree(title, text):
    phd = re.search(r"(?i)\bph\.?d|doctora|promovend", title)
    ms = re.search(r"(?i)\bm\.?sc\b|\bmaster|\bm\.?s\.?\b(?=[ /])", title)
    if phd and ms:
        return "Both"
    if phd:
        return "PhD"
    if ms:
        return "MS"
    return "PhD" if re.search(r"(?i)ph\.?d (position|student|candidate|fellowship|scholarship)|doctoral (position|candidate|student|researcher)", text[:2500]) else None


AGGREGATORS = r"phdfinder|agristok|researchersjob|opportunitiesforyouth|scholaridea|vacancyedu|opportunitiescorners|scholars4dev|opportunitydesk|phdscanner|applykite|euraxess"
NOT_ADVERT = r"facebook|twitter|x\.com|linkedin|instagram|youtube|t\.me|telegram|whatsapp|google|pinterest|wordpress|gravatar|doubleclick|w3\.org|schema\.org|cloudflare|partner\.|affiliat|fintiba|expatrio|mawista|coracle|amazon|amzn|grammarly|wise\.com|preply|udemy|coursera|patreon|paypal|buymeacoffee|coff\.ee|ko-fi"   # adverts and shops, never the university


def original_advert(page, url):
    """On a listing site, find the link to the university's own advert."""
    here, best = urllib.parse.urlparse(url).netloc.replace("www.", ""), None
    for x in links(page, url, 3):
        host = urllib.parse.urlparse(x["url"]).netloc.lower()
        if here.split(".")[0] in x["url"].lower() or re.search(NOT_ADVERT + "|" + AGGREGATORS, host) or len(urllib.parse.urlparse(x["url"]).path) < 4:
            continue
        if re.search(r"(?i)original|official|apply|advert|vacancy|application|position|more information", x["title"] + " " + x["url"]):
            return x["url"]
        if re.search(r"uni|\.edu|\.ac\.|jobs?\b|career|recruit|varbi|reachmee|jobbnorge|hr-manager|academictransfer", host):
            best = best or x["url"]
    return best


def extras(text):
    """Details that help you decide and write: English score, email, start, length."""
    ielts = re.search(r"(?i)ielts[^.\d]{0,60}(\d(?:\.\d)?)", text)
    mail = [m for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text) if not re.search(r"(?i)no-?reply|privacy|webmaster|example|support|info@", m)]
    start = re.search(r"(?i)(?:start(?:ing)? date|preferred start|expected start|start of employment)[^A-Za-z0-9]{0,4}((?:\w+ ){0,3}\w* ?20\d\d)", text)
    long = re.search(r"(?i)\b((?:three|four|3|4|2|two)(?:\.5)?)[- ]years?\b", text)
    return float(ielts.group(1)) if ielts and 4 <= float(ielts.group(1)) <= 9 else None, mail[0] if mail else "", re.sub(r"(?i)^(?:(?:date|is|from|on|the|as|of|by) )+", "", start.group(1).strip()) if start else "", long.group(0) if long else ""


def judge(item, page, today, min_fit):
    """Return a desk record, or None with the reason it was left out."""
    title, text = item["title"], " ".join((item.get("desc", ""), page, item.get("official_text", ""))).strip()
    if re.search(NOT_STUDENT, title.lower()):
        return None, "not a student place"
    if re.search(OFF_TOPIC, title.lower()):
        return None, "outside your subjects"
    deg = degree(title, text)
    if not deg:
        return None, "not a master's or PhD"
    place = where(title + " " + item.get("country", ""), item["url"], text)
    if not place:
        return None, "outside your countries, or country unknown"
    if re.search(CLOSED_TO_HIM, text.lower()):
        return None, "not open or not funded for you"
    money = re.search(FUNDED, (title + " " + text).lower())
    if not money:
        return None, "no funding stated"
    if place[0] == "United Kingdom" and (re.search(UK_FEES, text.lower()) or not re.search(OPEN_WORLD, text.lower())):
        return None, "UK fees or UK students only"
    checks = [deadline(t, today) for t in (item.get("official_text", ""), page, item.get("desc", "")) if t]
    if any(expired for _, expired in checks):
        return None, "closed"
    due = next((d for d, _ in checks if d), None)
    ielts, mail, start, length = extras(text)
    if ielts and ielts > 7:
        return None, "asks for more than IELTS 7.0"
    fit, why, fields = score(title, text)
    if fit < min_fit:
        return None, "weak profile match"
    pays = re.finditer(r"(?:€|eur|£|gbp|\$|usd|sek|dkk|nok|chf)\s?\d[\d., ]{2,8}(?:\s?(?:-|–|to)\s?(?:€|£|\$)?\s?\d[\d., ]{2,8})?(?:[^.]{0,25}(?:month|year|annum))?", text.lower())
    pay = next((p for p in pays if int("0" + re.sub(r"\D", "", re.split(r"[.,]\d\d?(?!\d)", re.search(r"\d[\d., ]*", p.group(0)).group(0))[0])) >= 400), None)   # small sums are fees
    prof = re.search(r"\b(?:Prof(?:essor)?\.?|Dr\.?)(?: Dr\.?)? ((?:[A-ZÀ-Ý][\w'’-]+ ?){1,3})", text)
    country, region, flag = place
    name = re.sub(r"\s+", " ", title).strip(" –-|")[:170]
    note = f"Advert mentions: {pay.group(0).strip().rstrip('.,')}" if pay else f"Advert mentions: {money.group(0)}"
    return {
        "id": "auto-" + hashlib.sha1(item["url"].encode()).hexdigest()[:10], "auto": True, "found": today.isoformat(), "degree": deg, "prof": deg != "MS",
        "level": "Professor/Lab" if deg != "MS" else "University", "type": "Found automatically", "name": name, "short": name if len(name) < 90 else name[:87] + "…",
        "region": region, "country": country, "flags": [flag], "hosts": ("With " + prof.group(0).strip() + " · " if prof else "") + "Source: " + item["source"],
        "duration": length or "See the advert", "intake": start or "See the advert", "deadline": due, "dateStatus": "confirmed" if due else "tba", "deadlineTime": "", "fields": fields,
        "funding": {"level": "Full", "tuition": "Confirm on the advert", "stip": {"amt": None, "cur": "EUR", "per": "month", "note": note}, "travel": "Not stated", "housing": "Not stated", "insurance": "Not stated", "total": note + ". Confirm that tuition and living costs are both covered."},
        "english": {"text": f"IELTS {ielts}" if ielts else "See the advert", "ielts": ielts, "moi": None}, "fee": {"free": None, "text": "See the advert"}, "bd": {"eligible": None, "note": "Confirm on the advert"},
        "second": {"ok": True if deg == "PhD" else None, "note": "A PhD normally asks for a master's degree." if deg == "PhD" else "Confirm on the advert"},
        "apply": item.get("official") or item["url"], "official": item.get("official") or item["url"], "listing": item["url"],
        "src": [{"t": t, "u": u} for t, u in ([("University advert", item["official"])] if item.get("official") else []) + [(item["source"], item["url"])]],
        "verify": {"level": LEVEL, "checked": today.isoformat(), "note": "Found by the automatic finder. No person has checked it yet, so read the advert first."},
        "cautions": ["Found automatically: confirm funding, deadline and eligibility on the advert."],
        "docs": ["CV + publication list", "Motivation letter for this project", "Transcripts and degree certificates", "2 referee contacts", "IELTS report"],
        "fit": {"score": fit, "comp": "High", "why": why, "gaps": [], "plan": ["Read the full advert.", ("Email " + mail if mail else "Email the professor") + " with a short, specific question."], "sop": "—"},
    }, "kept"


def links(page, base, shortest=18):
    """Links with a meaningful label, plus the text around each one."""
    out, seen = [], set()
    for m in re.finditer(r'(?is)<a\b[^>]*?href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', page):
        label, url = clean(m.group(2)), urllib.parse.urljoin(base, html.unescape(m.group(1)))
        if shortest <= len(label) <= 220 and url.startswith("http") and url not in seen:
            seen.add(url)
            out.append({"title": label, "url": url, "desc": clean(page[m.end():m.end() + 900])[:350]})
    return out


def raw_links(page, base, match):
    """Openings that a page keeps in its scripts, not in normal links. The title is taken from the address."""
    out, seen = [], set()
    for u in re.findall(r"(?:https?:/)?/[\w./?=&;%:,-]{8,240}", page.replace("\\u002F", "/").replace("\\/", "/")):
        url = urllib.parse.urljoin(base, html.unescape(u))
        slug = re.sub(r"[-_]+", " ", max(urllib.parse.urlparse(url).path.split("/"), key=len))
        if re.search(match, url) and url not in seen and len(re.findall(r"[a-z]{3,}", slug.lower())) >= 3:
            seen.add(url)
            out.append({"title": slug[:1].upper() + slug[1:], "url": url, "desc": ""})
    return out


def read_source(s, fetch, parse_feed):
    got, raw = [], ""
    for n in range(1, s.get("pages", 1) + 1):   # deeper pages of the same search
        time.sleep(s.get("pause", 0))
        raw = fetch(s["url"] + (s.get("paging", "&paged={n}").format(n=n, m=n - 1) if n > 1 else ""), 25)
        got += (parse_feed(raw) if s["type"] == "rss" else []) or links(raw, s["url"])
    if s.get("match"):
        got = [g for g in got if re.search(s["match"], g["url"])] or raw_links(raw, s["url"], s["match"])
    return got, raw


SUBJECT = r"(?i)food|chem|analy|nutri|bio|process|safety|statist|engineer|product|sensory|ferment|quality|data|thesis|internship|enzym|toxic|packag|agri|crop|plant|protein|molecul|spectr|research method|innovation|sustainab|physic|dairy|material|environment|machine learning"
NOT_COURSE = r"(?i)apply|applic|admission|deadline|cookie|contact|news|log ?in|privacy|scholarship|\bfees?\b|visa|alumni|@|https?:|read more|download|faculty of|department of|university|event|vacanc|job|library|campus|linkedin|student life"
CURRICULUM = r"(?i)curricul|course (list|catalog|overview|content|structure)|\bcourses\b|modules|study (plan|programme|program)\b|(programme|program) (structure|content)|syllab"


CREDIT = r"(?i)\b\d{1,2}(?:[.,]\d)? ?(?:ects|credits?|cr\b|cp\b)|\b[A-Z]{2,5}[- ]?\d{3,5}\b"


def courses_in(page):
    """Course names, only from lines that also show credits or a course code. Anything else is usually a menu."""
    out = []
    for m in re.finditer(r"(?is)<(tr|li|h3|h4|h5|p)\b[^>]*>(.*?)</\1>", page):
        line = clean(re.sub(r"(?i)</t[dh]>", " | ", m.group(2)))
        if len(line) > 160 or not re.search(CREDIT, line):
            continue
        for t in line.split(" | "):
            t = re.sub(r"\(\s*\)", "", re.sub(CREDIT, "", t)).strip(" -–:;,.|()")
            if 8 <= len(t) <= 80 and 2 <= len(t.split()) <= 10 and re.search(SUBJECT, t) and not re.search(NOT_COURSE, t):
                if t.lower() not in {x.lower() for x in out}:
                    out.append(t)
                break
    return out[:14] if len(out) >= 4 else []


DULL = r"(?i)^(explore|apply|list of|start working|thank you|welcome|find|search|browse|sign|log ?in|we use)\b|cookie|apply now|javascript|top job board|browser"


def study_details(cfg, data, old, today, fetch, allowed, log):
    """Read official pages for a short overview and course names, which the desk uses in its SOP guide."""
    shared = {}
    for d in data:
        shared[d.get("official")] = shared.get(d.get("official"), 0) + 1
    age = lambda d: old.get(d["id"], {}).get("checked", "")
    todo = [d for d in data if d.get("official") and not d.get("courses") and shared[d["official"]] <= 2 and (not age(d) or (today - dt.date.fromisoformat(age(d))).days > 30)]
    todo.sort(key=lambda d: (age(d), -d["fit"]["score"]))
    read = 0
    for d in todo[: cfg.get("details_per_run", 25)]:
        rec, url = {"checked": today.isoformat(), "about": "", "courses": [], "url": d.get("curriculum") or d["official"]}, d.get("curriculum") or d["official"]
        try:
            page = fetch(url, 20) if allowed(url) else ""
            m = re.search(r'(?is)<meta[^>]+(?:name|property)=["\'](?:og:)?description["\'][^>]*content=["\'](.*?)["\']', page)
            page = main_part(page)
            about = next((p for p in [clean(m.group(1)) if m else ""] + [clean(x) for x in re.findall(r"(?is)<p\b[^>]*>(.*?)</p>", page)] if len(p) > 80 and re.search(SUBJECT, p) and not re.search(DULL, p)), "")
            rec["about"] = about if len(about) <= 220 else about[:217].rsplit(" ", 1)[0] + "…"
            rec["courses"] = courses_in(page)
            near = [x["url"] for x in links(page, url, 6) if re.search(CURRICULUM, x["title"]) and urllib.parse.urlparse(x["url"]).netloc == urllib.parse.urlparse(url).netloc]
            for u in near[:3]:
                more = courses_in(main_part(fetch(u, 20))) if allowed(u) else []
                if len(more) > len(rec["courses"]):
                    rec["courses"], rec["url"] = more, u
            read += 1
        except Exception:
            pass
        old[d["id"]] = rec
    ids = {d["id"] for d in data}
    log(f"study details: {read} pages read, courses known for {sum(bool(v['courses']) for v in old.values())} openings")
    return {k: v for k, v in old.items() if k in ids}


RESEARCH = [  # topic shown on the desk, search words (from Shadman's thesis, papers and lab skills)
    ("By-product valorisation", 'food AND (by-product OR "side stream" OR valorization) AND extraction'),
    ("Functional foods and bioactives", '("functional food" OR nutraceutical) AND bioactive AND plant'),
    ("LC-MS and food analysis", 'food AND ("mass spectrometry" OR chemometrics OR FTIR) AND (authenticity OR adulteration OR metabolomics)'),
    ("Machine learning in food", 'food AND "machine learning" AND (processing OR quality OR extraction)'),
    ("Plant proteins", '"plant protein" AND extraction AND functional'),
    ("Ultrasound and enzyme extraction", '(ultrasound OR enzyme) AND "assisted extraction" AND food'),
    ("Dietary fibre and health", '"dietary fiber" AND ("high-fat diet" OR obesity OR gut)'),
    ("Food safety", '"food safety" AND detection AND (contaminant OR mycotoxin)')]
AREAS = ["NL|DK|SE|NO|FI|BE|DE|AT|CH", "IE|GB|FR|ES|PT|IT|PL|CZ|HU|EE|GR", "US|CA", "KR|JP|SA|TR"]


def professors(state, old, today, fetch, log, per_run=4):
    """Find senior authors with several recent papers on your topics (OpenAlex, a free research database)."""
    jobs = [(t, q, a) for t, q in RESEARCH for a in AREAS]
    pos, known = state.get("prof_pos", 0) % len(jobs), {p["id"]: p for p in old if (today - dt.date.fromisoformat(p["seen"])).days <= 120}
    for _ in range(per_run):
        topic, query, area = jobs[pos]
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "search": query, "filter": f"from_publication_date:{today.year - 2}-01-01,type:article,authorships.countries:{area}",
            "per_page": 100, "select": "title,doi,publication_year,authorships",
            **({"api_key": os.environ["OPENALEX_KEY"]} if os.environ.get("OPENALEX_KEY") else {})})
        try:
            works = json.loads(fetch(url, 40)).get("results", [])
        except Exception as e:      # daily free limit reached, or no answer: try the same job next time
            log("professor search stopped:", str(e)[:80])
            break
        found = {}
        for w in works:
            for a in w.get("authorships") or []:
                who, homes = a.get("author") or {}, [i for i in a.get("institutions") or [] if i.get("country_code") in area.split("|")]
                if a.get("author_position") == "last" and who.get("id") and homes and w.get("title"):
                    p = found.setdefault(who["id"].rsplit("/", 1)[-1], {"name": who.get("display_name", ""), "inst": homes[0]["display_name"], "cc": homes[0]["country_code"], "papers": []})
                    p["papers"].append({"t": clean(w["title"])[:200], "u": w.get("doi") or "", "y": w.get("publication_year")})
        for pid, p in found.items():
            if len(p["papers"]) < 2:
                continue
            rec = known.setdefault(pid, {"id": pid, "topics": [], "papers": [], "seen": ""})
            seen = {x["t"] for x in rec["papers"]}
            rec.update(name=p["name"], inst=p["inst"], cc=p["cc"], seen=today.isoformat(), topics=sorted(set(rec["topics"]) | {topic}),
                       papers=sorted(rec["papers"] + [x for x in p["papers"] if x["t"] not in seen], key=lambda x: -(x["y"] or 0))[:6])
        pos = (pos + 1) % len(jobs)
    state["prof_pos"] = pos
    out = sorted(known.values(), key=lambda p: (-len(p["topics"]), -len(p["papers"])))[:500]
    log(f"professors: {len(out)} known, next search {pos + 1} of {len(jobs)}")
    return out


def linkedin_alerts(log):
    """Read your own LinkedIn job-alert emails (read-only). LinkedIn does not allow robots on its website."""
    user, pw = os.environ.get("GMAIL_USER"), os.environ.get("GMAIL_APP_PASSWORD")
    if not (user and pw):
        return []
    out, seen = [], set()
    try:
        box = imaplib.IMAP4_SSL("imap.gmail.com", timeout=30)
        box.login(user, pw)
        box.select("INBOX", readonly=True)
        since = (dt.date.today() - dt.timedelta(days=3)).strftime("%d-%b-%Y")
        _, ids = box.search(None, f'(FROM "linkedin.com" SINCE {since})')
        for num in ids[0].split()[-25:]:
            _, data = box.fetch(num, "(BODY.PEEK[])")
            msg = email.message_from_bytes(data[0][1])
            if "job" not in (msg.get("From", "") + msg.get("Subject", "")).lower():
                continue
            for part in msg.walk():
                if part.get_content_type() != "text/html":
                    continue
                body = part.get_payload(decode=True).decode(part.get_content_charset() or "utf-8", "replace")
                for it in links(body, "https://www.linkedin.com"):
                    m = re.search(r"/jobs/view/(\d+)", urllib.parse.unquote(it["url"]))
                    if m and m.group(1) not in seen:
                        seen.add(m.group(1))
                        out.append({**it, "url": "https://www.linkedin.com/jobs/view/" + m.group(1), "source": "LinkedIn job alert"})
        box.logout()
    except Exception as e:
        log("LinkedIn alerts could not be read:", type(e).__name__)
    return out


def run(cfg, state, curated, old, details, today, fetch, parse_feed, log):
    """Return (all automatic records, only the new ones, health of each source, study details)."""
    robots, health, items = {}, [], []

    def allowed(url):
        host = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(url))
        if host not in robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                rp.parse(fetch(host + "/robots.txt", 12).splitlines())
            except Exception:
                rp.parse([])
            robots[host] = rp
        return robots[host].can_fetch("ScholarshipDeskNotifier", url)

    for s in cfg.get("sources", []):
        try:
            if not allowed(s["url"]):
                raise PermissionError("the site asks robots not to read this page")
            got, raw = read_source(s, fetch, parse_feed)
            items += [{**g, "source": s["name"], "country": s.get("country", "")} for g in got]
            if not got:
                log("nothing readable:", s["name"], len(raw), "characters,", [x["url"] for x in links(raw, s["url"], 4)][:12])
            health.append({"name": s["name"], "ok": bool(got), "items": len(got), **({} if got else {"note": "the site opened, but shows no openings to a robot"})})
        except Exception as e:
            health.append({"name": s["name"], "ok": False, "items": 0, "note": str(e)[:90]})
    alerts = linkedin_alerts(log)
    items += alerts
    health.append({"name": "LinkedIn job alerts (from your email)", "ok": bool(os.environ.get("GMAIL_APP_PASSWORD")), "items": len(alerts)})

    seen = {k: v for k, v in state.get("auto_seen", {}).items() if (today - dt.date.fromisoformat(v)).days < 20}
    keep = [d for d in old if (d.get("deadline") or "9999") >= today.isoformat() and (d.get("deadline") or (today - dt.date.fromisoformat(d["found"])).days <= 45)
            and not any(same(d["name"], c["name"]) for c in curated)]
    known, new, opened = {d.get("listing") or d["apply"] for d in keep} | {d.get("apply") for d in curated}, [], 0
    min_fit = cfg.get("auto_min_fit", 72)
    for it in items:
        key = hashlib.sha1(it["url"].encode()).hexdigest()[:16]
        if it["url"] in known or key in seen or not it["title"]:
            continue
        if not score(it["title"], "")[0] or re.search(NOT_STUDENT + "|" + OFF_TOPIC, it["title"].lower()):
            seen[key] = today.isoformat()
            continue
        if opened >= cfg.get("max_open", 60):
            break  # the rest is read on the next run
        page = ""
        if "linkedin.com" not in it["url"]:
            opened += 1
            try:
                raw = fetch(it["url"], 20) if allowed(it["url"]) else ""
                page = clean(main_part(raw))[:9000]
                if raw and re.search(AGGREGATORS, urllib.parse.urlparse(it["url"]).netloc):
                    own = original_advert(raw, it["url"])     # go one step deeper, to the university's own page
                    if own and allowed(own):
                        it = {**it, "official": own}
                        it["official_text"] = clean(main_part(fetch(own, 20)))[:14000]
            except Exception:
                pass
        elif re.search(r"(?i)ph\.?d|doctora", it["title"]):
            it = {**it, "desc": it["desc"] + " paid position"}  # LinkedIn lists jobs; confirm the pay on the advert
        rec, why = judge(it, page, today, min_fit)
        seen[key] = today.isoformat()
        if rec and not any(same(rec["name"], d["name"]) for d in curated + keep + new):
            new.append(rec)
    state["auto_seen"] = seen
    everything = sorted(keep + new, key=lambda d: (-d["fit"]["score"], d.get("deadline") or "9999"))[: cfg.get("max_auto", 80)]
    log(f"finder: {len(items)} items read, {opened} adverts opened, {len(new)} new matches, {len(everything)} kept; {sum(h['ok'] for h in health)} of {len(health)} sources worked")
    return everything, new, health, study_details(cfg, curated + everything, details, today, fetch, allowed, log)

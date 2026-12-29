#!/usr/bin/env python3
"""Check a showrunner kit: do the pieces agree, and is every claim backed by the brief?

Usage: python3 gate.py <kit-folder> [--json]
Standard library only. Reads files, changes nothing. Exit code 1 if anything FAILs.
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BLOCK = {"p", "div", "section", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "tr", "header", "footer",
         "main", "article", "figure", "figcaption", "blockquote", "label", "button", "summary", "details", "dt",
         "dd", "br", "option", "form", "nav", "ul", "ol", "a"}
# Claims that need a fact behind them even without a number.
CLAIMS = [
    r"award[- ]winning", r"trusted by", r"loved by", r"as seen (?:in|on)", r"#\s?1\b", r"number one",
    r"\bcertified\b", r"\blicen[sc]ed\b", r"\binsured\b", r"\baccredited\b", r"guarantee(?!d to)\w*",
    r"money[- ]back", r"clinically proven", r"best[- ]selling", r"five[- ]star", r"family[- ]owned",
    r"limited time", r"only \w+ (?:left|spots?|places?|slots?)", r"selling fast", r"offer ends", r"happy customers",
    r"risk[- ]free",
]
FILLER = [r"lorem ipsum", r"\bTODO\b", r"\bTBC\b", r"your (?:company|business) name", r"\bXXX+\b", r"555-\d{4}"]
STALE = [r"\belevate your\b", r"\bunlock (?:the|your)\b", r"\bseamless(?:ly)?\b", r"where \w+ meets \w+",
         r"\bin today's fast[- ]paced\b", r"\bnot just an? \w+[.,;:—-]+ ?it'?s\b", r"\bunleash\b", r"\bgame[- ]chang"]
BLANK = re.compile(r"\[([A-Za-z][^\[\]\n]{1,60})\](?!\()")
# A number, with whatever makes it a claim around it.
NUMBER = re.compile(r"(?<![\w#&.])([$£€]\s?)?(\d[\d,]*(?:\.\d+)?)\s?(%|\+|x\b|k\b|m\b|/5\b)?", re.I)


def squash(text):
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text.replace("\u00a0", " ")).strip()


def plain(text):
    return re.sub(r"[^\w£$€%' ]+", "", squash(text).lower()).strip()


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.text, self.h1, self.quotes, self.ctas = [], [], [], [], []
        self.imgs, self.metas, self.ldjson, self.inputs, self.links = [], {}, [], [], []
        self.labels_for, self.css, self.js, self.title = set(), [], [], ""
        self.lang, self.canonical, self.has_video = None, None, False
        self.script_src, self.styles_href, self.drawn = [], [], []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag in BLOCK:
            self.text.append("\n")
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "meta":
            self.metas[(a.get("name") or a.get("property") or "").lower()] = a.get("content", "")
        elif tag == "link":
            if "canonical" in a.get("rel", ""):
                self.canonical = a.get("href")
            if "stylesheet" in a.get("rel", ""):
                self.styles_href.append(a.get("href", ""))
        elif tag == "video":
            self.has_video = True
        elif tag in ("input", "select", "textarea"):
            a["_tag"], a["_in_label"] = tag, any(t == "label" for t, _ in self.stack)
            self.inputs.append(a)
        elif tag == "label" and a.get("for"):
            self.labels_for.add(a["for"])
        elif tag == "h1":
            self.h1.append("")
        elif tag == "blockquote":
            self.quotes.append("")
        elif tag == "script" and a.get("src"):
            self.script_src.append(a["src"])
        if tag == "a":
            self.links.append(a.get("href", ""))
        if "data-cta" in a:
            self.ctas.append({"text": "", "href": a.get("href"), "tag": tag, "aria": a.get("aria-label", "")})
            a["_cta"] = len(self.ctas) - 1
        if tag not in VOID:
            self.stack.append((tag, a))

    def handle_endtag(self, tag):
        if tag in BLOCK:
            self.text.append("\n")
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        tags = [t for t, _ in self.stack]
        if "script" in tags:
            kind = self.stack[-1][1].get("type", "")
            (self.ldjson if "ld+json" in kind else self.js).append(data)
            return
        if "style" in tags:
            self.css.append(data)
            return
        if "title" in tags and "svg" not in tags:
            self.title += data
            return
        if "h1" in tags and self.h1:
            self.h1[-1] += data + " "
        if "blockquote" in tags and self.quotes:
            self.quotes[-1] += data
        for _, a in self.stack:
            if "_cta" in a:
                self.ctas[a["_cta"]]["text"] += data
        # Words in a drawing (door numbers, labels) are only worth a second look.
        (self.drawn if "svg" in tags else self.text).append(data + ("\n" if "svg" in tags else ""))


class Report:
    def __init__(self):
        self.rows, self.seen = [], set()

    def add(self, level, where, message):
        if (level, where, message) not in self.seen:
            self.seen.add((level, where, message))
            self.rows.append({"level": level, "where": where, "message": message})


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        yield str(value)


UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
         "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: i * 10 for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
WORDS = re.compile(r"\b(?:(%s)(?:[- ](%s))?|(%s))\b(?:\s(hundred|thousand|million))?" % (
    "|".join(TENS), "|".join(list(UNITS)[1:10]), "|".join(UNITS)), re.I)
SCALE = {"hundred": 100, "thousand": 1000, "million": 1000000}
GUESS = re.compile(r"\b(guess\w*|assum\w*|typical|industry average|invented|made up)\b", re.I)


def digits(text):
    """Write number words as figures, so 'eleven years' is checked like '11 years'."""
    def one(m):
        n = TENS[m.group(1).lower()] + UNITS.get((m.group(2) or "").lower(), 0) if m.group(1) else UNITS[m.group(3).lower()]
        return str(n * SCALE.get((m.group(4) or "").lower(), 1))
    text = re.sub(r"\ban? (?=(?:hour|minute|day|week|month|year|hundred|thousand|million)\b)", "one ", text, flags=re.I)
    return WORDS.sub(one, text)


def numbers(text):
    return {m.group(2).replace(",", "").rstrip(".") for m in NUMBER.finditer(digits(text))}


def check_brief(brief, rep):
    where = "brief.json"
    for path in ("business", "promise", "offer.name", "offer.for", "action.label", "action.next",
                 "direction.world", "direction.signature"):
        node = brief
        for key in path.split("."):
            node = node.get(key) if isinstance(node, dict) else None
        if not node:
            rep.add("FAIL", where, f"'{path}' is empty")
    facts = brief.get("facts") or []
    if not isinstance(facts, list) or not all(isinstance(f, dict) for f in facts):
        rep.add("FAIL", where, "'facts' must be a list of objects with text, source and publish")
        facts = []
    for f in facts:
        if not f.get("source"):
            rep.add("FAIL", where, f"Fact has no source: \"{f.get('text', '')[:70]}\"")
        if "publish" not in f:
            rep.add("FAIL", where, f"Fact doesn't say if it can be published: \"{f.get('text', '')[:70]}\"")
        if f.get("publish") and GUESS.search(str(f.get("source", ""))):
            rep.add("FAIL", where, f"Marked publishable but the source is a guess: \"{f.get('text', '')[:70]}\"")
    if isinstance(brief.get("offer"), dict) and not brief["offer"].get("source"):
        rep.add("FAIL", where, "'offer.source' is empty: say who confirmed the offer and price")
    problems = brief.get("problems") or []
    if len(problems) != 3:
        rep.add("WARN", where, f"{len(problems)} problems listed; the kit is built on three")
    for p in problems:
        if isinstance(p, dict) and not p.get("source"):
            rep.add("WARN", where, f"Problem has no source: \"{p.get('words', '')[:70]}\"")
    if len(squash(str(brief.get("promise", ""))).split()) > 14:
        rep.add("WARN", where, "The promise is over 14 words; it won't be read at a glance")
    for b in brief.get("blanks") or []:
        rep.add("BLANK", where, f"Needed from the user: {b}")
    return facts


def evidence(brief, facts):
    """What customer-facing pieces may lean on. Guesses and unpublishable facts are left out, and so is
    anything we wrote ourselves (promise, fixes): those get checked, they don't prove themselves."""
    parts = [f.get("text", "") for f in facts if f.get("publish")]
    for key in ("business", "offer", "contact", "market"):
        parts.extend(strings(brief.get(key)))
    for p in brief.get("problems") or []:
        if isinstance(p, dict):
            if p.get("source") and not GUESS.search(str(p["source"])):
                parts.append(p.get("words", ""))
    return squash(" \n ".join(str(p) for p in parts))


def check_copy(text, where, proof, rep, small_ok=12):
    known, low = numbers(proof), proof.lower()
    for raw in text.split("\n"):
        line = squash(raw)
        if not line or re.search(r"©|copyright", line, re.I):
            continue
        figures = digits(line)
        for m in NUMBER.finditer(figures):
            money, num, unit = m.group(1), m.group(2).replace(",", "").rstrip("."), m.group(3)
            if num in known:
                continue
            try:
                small = float(num) <= small_ok and "." not in num
            except ValueError:
                continue
            tail = figures[m.end():m.end() + 14].lower()
            claim_word = re.match(r"\s*-?(star|year|review|client|customer|award|day|hour|minute|week|month)", tail)
            if small and not money and not unit and not claim_word:
                continue
            rep.add("FAIL", where, f"\"{m.group(0).strip()}\" isn't backed by the brief: \"{line[:90]}\"")
        for pat in CLAIMS:
            m = re.search(pat, line, re.I)
            if m and not re.search(pat, low, re.I) and not re.search(r"\b(no|not|never|don't|isn't|aren't|without)\b[^.]{0,30}$", line[:m.start()], re.I):
                rep.add("FAIL", where, f"Claim \"{m.group(0)}\" isn't backed by the brief: \"{line[:90]}\"")
        for pat in FILLER:
            if re.search(pat, line, re.I if "TODO" not in pat and "TBC" not in pat else 0):
                rep.add("FAIL", where, f"Filler text left in: \"{line[:90]}\"")
        for pat in STALE:
            m = re.search(pat, line, re.I)
            if m:
                rep.add("WARN", where, f"Tired phrase \"{m.group(0)}\": \"{line[:90]}\"")
        for m in BLANK.finditer(line):
            if m.group(1).lower() != "x":
                rep.add("BLANK", where, f"[{m.group(1)}] still to fill in")


def check_page(path, root, brief, proof, rep):
    where = str(path.relative_to(root))
    page = Page()
    page.feed(path.read_text(encoding="utf-8", errors="replace"))
    text = "".join(page.text)
    check_copy(text, where, proof, rep)
    check_copy("".join(page.drawn), where + " (words in a drawing)", proof, Soft(rep))

    css, js = "\n".join(page.css), "\n".join(page.js)
    for group, refs in (("css", page.styles_href), ("js", page.script_src)):
        for ref in refs:
            if re.match(r"(https?:)?//|data:", ref):
                continue
            f = path.parent / ref.split("?")[0].lstrip("/")
            if not f.is_file():
                rep.add("FAIL", where, f"Missing file: {ref}")
            elif group == "css":
                css += f.read_text(encoding="utf-8", errors="replace")
            else:
                js += f.read_text(encoding="utf-8", errors="replace")

    pitch = brief.get("job") == "pitch"
    # Head
    if not page.lang:
        rep.add("FAIL", where, "<html> has no lang")
    if "viewport" not in page.metas:
        rep.add("FAIL", where, "No viewport tag, so phones will show a shrunken page")
    title = squash(page.title)
    if not title:
        rep.add("FAIL", where, "No <title>")
    elif len(title) > 65:
        rep.add("WARN", where, f"Title is {len(title)} characters and may be cut off in search")
    if not page.metas.get("description"):
        rep.add("WARN" if pitch else "FAIL", where, "No meta description")
    check_copy(title + "\n" + page.metas.get("description", "") + "\n" + page.metas.get("og:description", ""), where + " <head>", proof, rep)
    noindex = "noindex" in page.metas.get("robots", "")
    if pitch:
        if not noindex:
            rep.add("FAIL", where, "A pitch concept must be noindex")
        if "unofficial" not in text.lower():
            rep.add("FAIL", where, "A pitch concept must say \"Unofficial concept\" on the page")
    else:
        if noindex:
            rep.add("WARN", where, "noindex is on: remove it before going live")
        if not page.canonical:
            rep.add("WARN", where, "No canonical link: add it once the web address is known")
        if not page.metas.get("og:title"):
            rep.add("WARN", where, "No sharing title (og:title)")

    # Promise and action
    if len(page.h1) != 1:
        rep.add("FAIL", where, f"{len(page.h1)} <h1> headings; there should be one")
    elif plain(page.h1[0]).replace(" ", "") != plain(str(brief.get("promise", ""))).replace(" ", ""):
        rep.add("FAIL", where, f"Headline \"{squash(page.h1[0])}\" isn't the brief's promise \"{brief.get('promise')}\"")
    action = brief.get("action") or {}
    offer = str((brief.get("offer") or {}).get("name", ""))
    if offer and plain(offer) not in plain(text):
        rep.add("WARN" if pitch else "FAIL", where, f"The offer's name \"{offer}\" never appears")
    if len(page.ctas) < (1 if pitch else 2):
        rep.add("FAIL", where, f"{len(page.ctas)} main buttons marked data-cta; expected at least {1 if pitch else 2}")
    for c in page.ctas:
        label = plain(c["text"]) or plain(c["aria"])
        if label != plain(str(action.get("label", ""))):
            rep.add("FAIL", where, f"Main button says \"{squash(c['text'])}\", brief says \"{action.get('label')}\"")
        if c["tag"] == "a" and c["href"] in (None, "", "#"):
            rep.add("FAIL", where, "A main button goes nowhere (href is empty or #)")
    ids = set(re.findall(r"\bid=[\"']([^\"']+)", path.read_text(encoding="utf-8", errors="replace")))
    for href in page.links:
        if href.startswith("#") and len(href) > 1 and href[1:] not in ids:
            rep.add("FAIL", where, f"Link to {href} but nothing on the page has that id")

    # Quotes are claims too
    for q in page.quotes:
        body = plain(re.split(r"\s[\u2014\u2013-]\s", squash(q))[0])
        if body and body[:60] not in plain(proof):
            rep.add("FAIL", where, f"Quote isn't in the brief, so nobody can say who said it: \"{squash(q)[:80]}\"")

    # Pictures
    for img in page.imgs:
        src = img.get("src", "")
        short = src[:50]
        if "alt" not in img:
            rep.add("FAIL", where, f"Picture has no alt attribute: {short}")
        if not (img.get("width") and img.get("height")):
            rep.add("WARN", where, f"Picture has no width and height, so the page will jump: {short}")
        if src and not re.match(r"(https?:)?//|data:|blob:", src) and not (path.parent / src.split("?")[0].lstrip("/")).is_file():
            rep.add("FAIL", where, f"Missing picture: {short}")

    # Form
    for i in page.inputs:
        if i.get("type") in ("hidden", "submit", "button", "reset", "image"):
            continue
        if not (i["_in_label"] or i.get("id") in page.labels_for or i.get("aria-label") or i.get("aria-labelledby")):
            rep.add("FAIL", where, f"Form field has no label: {i.get('name') or i.get('id') or i['_tag']}")
        if i.get("type") == "checkbox" and "checked" in i:
            rep.add("FAIL", where, "A tick box is already ticked. If it's for consent, that isn't consent")
    if any(i.get("type") in ("email", "tel") for i in page.inputs) and not re.search(r"privacy", text, re.I):
        rep.add("WARN", where, "The form collects contact details but the page never mentions privacy")

    # Motion
    moves = re.search(r"@keyframes|animation(?:-name)?\s*:|transition\s*:", css) or \
        re.search(r"requestAnimationFrame|gsap|ScrollTrigger|\.animate\(|THREE\.", js) or page.has_video
    if moves and "prefers-reduced-motion" not in css + js:
        rep.add("FAIL", where, "The page moves but ignores prefers-reduced-motion")

    # Structured data
    if not page.ldjson and not pitch:
        rep.add("WARN", where, "No structured data (JSON-LD)")
    for block in page.ldjson:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as e:
            rep.add("FAIL", where, f"Structured data doesn't parse: {e}")
            continue
        flat = json.dumps(data)
        if "aggregateRating" in flat or '"Review"' in flat:
            if not re.search(r"review|rating|star", " ".join(f.get("text", "") for f in brief.get("facts") or [] if isinstance(f, dict) and f.get("publish")), re.I):
                rep.add("FAIL", where, "Structured data has ratings or reviews the brief doesn't back")


def check_docs(root, brief, proof, rep):
    offer = str((brief.get("offer") or {}).get("name", ""))
    ads = root / "ads.md"
    if ads.is_file():
        text = ads.read_text(encoding="utf-8", errors="replace")
        # Only what the public would read. Planning notes may hold budgets and sums.
        public = [m.group(2) for m in re.finditer(r"^[\s*_>-]*(Text|Primary text|Headline|Description|Caption|Script|On image|On screen)[*_]*\s*:[*_]*\s*((?:.|\n(?!\s*\n|[\s*_>-]*[A-Z][\w ]{2,24}[*_]*:|#))*)", text, re.M | re.I)]
        if not public:
            rep.add("FAIL", "ads.md", "No 'Text:' or 'Headline:' lines found, so the ads can't be checked")
        check_copy("\n".join(public), "ads.md", proof, rep)
        for part in re.split(r"^###\s+", text, flags=re.M)[1:]:
            name = part.split("\n", 1)[0].strip()
            if re.search(r"^[\s*_>-]*(?:Text|Primary text|Headline)\b", part, re.M | re.I) and offer and plain(offer) not in plain(part):
                rep.add("FAIL", "ads.md", f"\"{name[:60]}\" never names the offer \"{offer}\"")
    social = root / "social.md"
    if social.is_file():
        check_copy(social.read_text(encoding="utf-8", errors="replace"), "social.md", proof, Soft(rep))
    follow = root / "followup.md"
    if follow.is_file():
        text = follow.read_text(encoding="utf-8", errors="replace")
        sms = [squash(m.group(1)).strip("*_` ") for m in re.finditer(r"^[\s*_>`-]*SMS:[*_]*\s*(.+)$", text, re.M)]
        emails = re.findall(r"^[\s*_>`-]*EMAIL SUBJECT:", text, re.M)
        if not sms and not emails:
            rep.add("FAIL", "followup.md", "No 'SMS:' or 'EMAIL SUBJECT:' lines found, so the messages can't be checked")
        for s in sms:
            if len(s) > 160:
                rep.add("WARN", "followup.md", f"Text is {len(s)} characters, over 160: \"{s[:60]}...\"")
        if sms and not any("STOP" in s for s in sms):
            rep.add("FAIL", "followup.md", "No text says how to opt out (Reply STOP)")
        elif sms and "STOP" not in sms[0]:
            rep.add("WARN", "followup.md", "The first text doesn't say Reply STOP. Fine only if it just arranges what they asked for")
        if emails and not re.search(r"unsubscribe|opt out", text, re.I):
            rep.add("FAIL", "followup.md", "No email offers a way to unsubscribe")
        check_copy("\n".join(sms), "followup.md", proof, rep)
        for m in re.finditer(r"^[\s*_>`-]*EMAIL SUBJECT:.*(?:\n(?!#|[\s*_>`-]*SMS:).*)*", text, re.M):
            check_copy(m.group(0), "followup.md", proof, Soft(rep))


class Soft:
    """Social plans mix copy with notes to the poster, so unbacked numbers are a prompt to look."""
    def __init__(self, rep):
        self.rep = rep

    def add(self, level, where, message):
        self.rep.add("WARN" if level == "FAIL" else level, where, message)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    root = Path(args[0]).resolve()
    rep = Report()
    try:
        brief = json.loads((root / "brief.json").read_text(encoding="utf-8"))
        if not isinstance(brief, dict):
            raise ValueError("it must be an object")
    except (OSError, ValueError) as e:
        print(f"FAIL  brief.json can't be read: {e}")
        return 1
    facts = check_brief(brief, rep)
    proof = evidence(brief, facts)
    ours = [brief.get("promise", "")] + list(strings(brief.get("action")))
    ours += [p.get("fix", "") for p in brief.get("problems") or [] if isinstance(p, dict)]
    check_copy("\n".join(str(o) for o in ours), "brief.json", proof, rep)
    pages = sorted((root / "site").rglob("*.html")) if (root / "site").is_dir() else []
    if not pages:
        rep.add("FAIL", "site/", "No page found")
    for p in pages:
        if p.name == "index.html" and p.parent == root / "site":
            check_page(p, root, brief, proof, rep)
        else:
            other = Page()
            other.feed(p.read_text(encoding="utf-8", errors="replace"))
            check_copy("".join(other.text), str(p.relative_to(root)), proof, rep)
    check_docs(root, brief, proof, rep)
    if not (root / "LAUNCH.md").is_file():
        rep.add("WARN", "LAUNCH.md", "Handover not written yet")

    # The same gap shows up in the brief and on several pages. List it once.
    gaps, rest = {}, []
    for r in rep.rows:
        if r["level"] != "BLANK":
            rest.append(r)
            continue
        label = re.sub(r"^Needed from the user: |^\[|\] still to fill in$", "", r["message"])
        key = plain(label)
        key = next((k for k in gaps if k in key or key in k), key)
        gaps.setdefault(key, (label, []))[1].append(r["where"])
    rep.rows = rest + [{"level": "BLANK", "where": ", ".join(dict.fromkeys(w)), "message": label} for label, w in gaps.values()]

    order = {"FAIL": 0, "BLANK": 1, "WARN": 2}
    rep.rows.sort(key=lambda r: order[r["level"]])
    count = {k: sum(r["level"] == k for r in rep.rows) for k in order}
    if "--json" in sys.argv:
        print(json.dumps({"counts": count, "rows": rep.rows}, indent=2, ensure_ascii=False))
    else:
        for r in rep.rows:
            print(f"{r['level']:<5} {r['where']}: {r['message']}")
        print(f"\n{count['FAIL']} to fix, {count['BLANK']} for the user to fill in, {count['WARN']} to consider.")
        print("Not ready." if count["FAIL"] else "Gate passed. Now look at the page yourself.")
    return 1 if count["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())

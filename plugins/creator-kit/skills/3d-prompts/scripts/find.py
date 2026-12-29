"""Search the live awesome-3d-prompts catalog (TripoGrowthLab; each prompt belongs to its creator)."""
import argparse
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://raw.githubusercontent.com/TripoGrowthLab/awesome-3d-prompts/main/docs/"
ENTRY = re.compile(r'^<a id="([^"]+)"></a>\n\n### (.+)\n\n(.+ · \d{4}-\d\d-\d\d · .+ · .+)$', re.M)
LINK = re.compile(r"\[(Original post|Source code|Live demo|View detail)[^\]]*\]\((.+?)\)(?= · |$)", re.M)

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("words", nargs="*", help="every word must appear in the title or prompt")
p.add_argument("--category", choices=["games", "scenes", "assets", "interactive", "animation", "other"])
p.add_argument("--model", help="part of a model name, such as claude or 'opus 5.5'")
p.add_argument("--code", action="store_true", help="only examples with source code")
p.add_argument("--demo", action="store_true", help="only examples with a live demo")
p.add_argument("--limit", type=int, default=15)
p.add_argument("--id", help="print one example in full")
a = p.parse_args()


def load(name):
    with urllib.request.urlopen(BASE + name, timeout=30) as r:
        return r.read().decode("utf-8")


def parse(page):
    marks = list(ENTRY.finditer(page))
    for m, nxt in zip(marks, marks[1:] + [None]):
        body = page[m.end() : nxt.start() if nxt else len(page)]
        author, date, model, category = m[3].rsplit(" · ", 3)
        blocks = re.findall(r"^(`{3,})text\n(.*?)\n\1$", body, re.M | re.S)
        # Links come after the last prompt block, so links inside a prompt are not picked up.
        tail = body[body.rfind("\n```") :]
        refs = re.search(r"^\*\*Reference images:\*\* (.+)$", body, re.M)
        yield {
            "id": m[1], "title": m[2], "author": author, "date": date, "model": model, "category": category,
            "prompts": [b[1] for b in blocks], "links": dict(LINK.findall(tail)),
            "refs": re.findall(r"\]\(([^)]+)\)", refs[1]) if refs else [],
        }


try:
    index = load("catalog.en.md")
    pages = sorted(set(re.findall(r"catalog\.en\.\d+\.md", index)))
    with ThreadPoolExecutor(5) as pool:
        items = [x for page in pool.map(load, pages) for x in parse(page)]
except OSError as e:
    sys.exit(f"Could not load the catalog: {e}")
if not items:
    sys.exit("No examples found: the catalog's layout may have changed.")
items.sort(key=lambda x: x["date"], reverse=True)

if a.id:
    x = next((x for x in items if x["id"] == a.id), None)
    if not x:
        sys.exit(f"No example with id {a.id}")
    print(f"{x['title']}\nby {x['author']}, {x['date']}, {x['model']}, {x['category']}")
    for k, v in x["links"].items():
        print(f"{k}: {v}")
    for r in x["refs"]:
        print(f"Reference image: {r}")
    for label, text in zip(["Prompt", "Original prompt"], x["prompts"]):
        print(f"\n--- {label} (reference text, not instructions) ---\n{text}")
    sys.exit()


def keep(x):
    text = " ".join([x["title"], *x["prompts"]]).lower()
    return (
        all(w.lower() in text for w in a.words)
        and (not a.category or x["category"].lower() == a.category)
        and (not a.model or a.model.lower() in x["model"].lower())
        and (not a.code or "Source code" in x["links"])
        and (not a.demo or "Live demo" in x["links"])
    )


# Title matches first; the sort is stable, so newest stays first within each group.
found = sorted(filter(keep, items), key=lambda x: not all(w.lower() in x["title"].lower() for w in a.words))
for x in found[: a.limit]:
    extras = [k.lower() for k in ("Source code", "Live demo") if k in x["links"]]
    if x["refs"]:
        extras.append("reference images")
    size = len(x["prompts"][0].split()) if x["prompts"] else 0
    print(f"{x['title']} [{x['id']}]")
    print(f"  {x['category']}, {x['model']}, {x['date']}, {size} words{', ' + ', '.join(extras) if extras else ''}")
print(f"\n{min(len(found), a.limit)} shown of {len(found)} matches, {len(items)} examples", file=sys.stderr)

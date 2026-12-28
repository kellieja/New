"""Filter the live awesome-free-ai-apis provider list (CC BY 4.0, @RitOnchain)."""
import argparse
import json
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/RitOnchain/awesome-free-ai-apis/main/data/providers.json"

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--tier", choices=["permanent", "renewable", "trial"])
p.add_argument("--no-card", action="store_true")
p.add_argument("--no-phone", action="store_true")
p.add_argument("--anthropic", action="store_true", help="only Anthropic-compatible providers")
p.add_argument("--search", help="text to find in the name, offer or notes")
p.add_argument("--id")
p.add_argument("--full", action="store_true", help="also print notes and checks")
a = p.parse_args()

try:
    with urllib.request.urlopen(URL, timeout=30) as r:
        providers = json.load(r)
except (OSError, ValueError) as e:
    sys.exit(f"Could not load the provider list: {e}")


def keep(x):
    text = " ".join(str(x.get(k, "")) for k in ("name", "free_offer", "notes", "quota")).lower()
    return (
        (not a.id or x["id"] == a.id)
        and (not a.tier or x["tier"] == a.tier)
        and not (a.no_card and x.get("card"))
        and not (a.no_phone and x.get("phone"))
        and (not a.anthropic or x.get("anthropic"))
        and (not a.search or a.search.lower() in text)
    )


found = [x for x in providers if keep(x)]
for x in found:
    needs = [n for n in ("card", "phone") if x.get(n)]
    print(f"{x['name']} [{x['id']}] - {x['tier']}, needs {' and '.join(needs) or 'no card or phone'}")
    fields = ["free_offer", "rate_limit", "quota", "key_url", "base_url", "anthropic_url", "flags", "verified"]
    for k in fields + (["signup", "extra_setup", "notes", "verification"] if a.full else []):
        if x.get(k):
            print(f"  {k}: {', '.join(x[k]) if isinstance(x[k], list) else x[k]}")
print(f"\n{len(found)} of {len(providers)} providers", file=sys.stderr)

#!/usr/bin/env python3
"""Check a second-brain vault: links, lonely notes and source citations.

Usage: check_vault.py PROJECT_FOLDER [--sample N] [--seed N]
Reads only. Exits 1 if there are problems, 2 if the folder is not usable.
"""
import argparse
import random
import re
import sys
from pathlib import Path

LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
# The path may contain spaces and brackets, as in "raw/My paper (v2).txt:10".
CITE = re.compile(r"\(((?:raw|text)/[^\n:]+?):(\d+)(?:-(\d+))?\)")
# A source path in brackets with no usable line number.
LOOSE = re.compile(r"\((?:raw|text)/[^\n:()]+(?::(?!\d+(?:-\d+)?\))[^\n()]*)?\)")
SPECIAL = {"index", "contradictions"}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project", type=Path)
    ap.add_argument("--sample", type=int, default=0, help="print N random citations")
    ap.add_argument("--seed", type=int, help="repeat the same sample")
    args = ap.parse_args()

    root = args.project.resolve()
    wiki = root / "wiki"
    notes = sorted(wiki.rglob("*.md")) if wiki.is_dir() else []
    if not notes:
        print(f"No notes found in {wiki}")
        return 2

    problems, good, cache = [], [], {}
    names = {}
    for note in notes:
        key = note.stem.lower()
        if key in names:
            problems.append(f"same name twice: {names[key].relative_to(root)} and {note.relative_to(root)}")
        names[key] = note
    linked = set()

    def lines_of(rel):
        if rel not in cache:
            path = (root / rel).resolve()
            inside = any(path.is_relative_to(root / d) for d in ("raw", "text"))
            cache[rel] = (
                path.read_text(encoding="utf-8", errors="replace").splitlines()
                if inside and path.is_file() else None
            )
        return cache[rel]

    for note in notes:
        rel, me = note.relative_to(root), note.stem.lower()
        text = note.read_text(encoding="utf-8", errors="replace")
        for target in LINK.findall(text):
            key = target.strip().split("/")[-1].lower().removesuffix(".md")
            if key not in names:
                problems.append(f"broken link: {rel} -> [[{target}]]")
            elif key != me and me not in SPECIAL:
                linked.add(key)
        cites = 0
        for num, line in enumerate(text.splitlines(), 1):
            for loose in LOOSE.findall(line):
                problems.append(f"citation without a line number: {rel}:{num} {loose}")
            for match in CITE.finditer(line):
                cites += 1
                src, start = match[1], int(match[2])
                end = int(match[3] or start)
                body = lines_of(src)
                if body is None:
                    problems.append(f"source not found: {rel}:{num} {match[0]}")
                elif not 1 <= start <= end <= len(body):
                    problems.append(f"line out of range: {rel}:{num} {match[0]} (file has {len(body)})")
                elif not any(s.strip() for s in body[start - 1:end]):
                    problems.append(f"cites a blank line: {rel}:{num} {match[0]}")
                else:
                    good.append((f"{rel}:{num}", line.strip(), match[0], body[start - 1:end]))
        if not cites and me not in SPECIAL:
            problems.append(f"no citations: {rel}")

    for key, note in names.items():
        if key not in linked and key not in SPECIAL:
            problems.append(f"no other note links here: {note.relative_to(root)}")

    print(f"{len(notes)} files, {len(good)} citations point at real lines, {len(problems)} problems")
    for problem in problems:
        print(f"- {problem}")
    if args.sample > 0 and good:
        picks = random.Random(args.seed).sample(good, min(args.sample, len(good)))
        print(f"\n{len(picks)} citations to judge by reading:")
        for i, (where, claim, cite, source) in enumerate(picks, 1):
            print(f"\n{i}. {where} {cite}\n   NOTE: {claim}")
            for s in source[:12]:
                print(f"   SOURCE: {s.strip()[:200]}")
            if len(source) > 12:
                print(f"   ... {len(source) - 12} more lines")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

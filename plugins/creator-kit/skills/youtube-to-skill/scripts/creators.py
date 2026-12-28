#!/usr/bin/env python3
"""Rank the YouTube creators who teach a job, from one or more searches.

  creators.py "meta ads tutorial" "facebook ads for beginners" [--when year|month|any]

Score: the square roots of the views of a creator's three best matching videos,
added up. So several good videos beat one hit of the same total. Standard library only; needs yt-dlp, or uv to run it.
Exit codes: 0 ok, 1 other error, 2 YouTube blocked the request, 3 nothing found.
"""
import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from urllib.parse import urlencode

from transcript import Failure, stamp, yt_dlp

# YouTube's own search filters: videos only, uploaded within the period.
FILTERS = {"any": "EgIQAQ==", "year": "EgQIBRAB", "month": "EgQIBBAB"}


def search(query, when, limit):
    url = "https://www.youtube.com/results?" + urlencode(
        {"search_query": query, "sp": FILTERS[when]})
    out = yt_dlp("--flat-playlist", "--playlist-end", str(limit), "-J", "--", url)
    return json.loads(out).get("entries") or []


def rank(videos, min_seconds):
    channels = {}
    for v in {v["id"]: v for v in videos}.values():
        if v.get("channel_id") and v.get("view_count") and (v.get("duration") or 0) >= min_seconds:
            channels.setdefault(v["channel_id"], []).append(v)
    for group in channels.values():
        group.sort(key=lambda v: -v["view_count"])
    return sorted(channels.values(), reverse=True,
                  key=lambda g: sum(v["view_count"] ** 0.5 for v in g[:3]))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--when", choices=FILTERS, default="year")
    ap.add_argument("--limit", type=int, default=40, help="videos per search")
    ap.add_argument("--min-minutes", type=float, default=4, help="skip shorter videos")
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()
    try:
        with ThreadPoolExecutor(3) as pool:
            found = pool.map(lambda q: search(q, args.when, args.limit), args.queries)
            videos = [v for result in found for v in result]
        creators = rank(videos, args.min_minutes * 60)
        if not creators:
            raise Failure("No matching videos. Try broader words or --when any.", 3)
    except Failure as error:
        print(error, file=sys.stderr)
        return error.code
    for place, group in enumerate(creators[:args.top], 1):
        link = group[0].get("uploader_url") or group[0].get("channel_url")
        views = median(v["view_count"] for v in group)
        print(f"{place}. {group[0]['channel']} | {len(group)} matching | "
              f"median {views:,.0f} views | {link}")
        for v in group[:3]:
            print(f"   - {v['view_count']:,} views, {stamp(v['duration'])}: {v['title']} | {v['url']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

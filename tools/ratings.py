#!/usr/bin/env python3
"""Prints today's US App Store ratings for the numbers in src/content.json. It changes nothing: copy them over by hand."""
import json, urllib.request
IDS = "1275945156 6742150522 1475886222 1525049175 1572645997 1602078972 1605491632 1615753081 342606477 6444313157 6450754039 6452725987 6467666216 6476044149 6478636110 6738170410 6738170494 6822074718 6746220284 6824291797".split()
rows = json.load(urllib.request.urlopen("https://itunes.apple.com/lookup?country=us&id=" + ",".join(IDS)))["results"]
rows.sort(key=lambda r: -r.get("userRatingCount", 0))
for r in rows:
    print(f'{r.get("userRatingCount", 0):>7,}  {r.get("averageUserRating", 0):.2f}  {r["trackId"]}  {r["trackName"]}')
total = sum(r.get("userRatingCount", 0) for r in rows)
print(f'{total:>7,}  {sum(r.get("userRatingCount", 0) * r.get("averageUserRating", 0) for r in rows) / total:.2f}  {len(rows)} apps (of {len(IDS)} asked)')

#!/usr/bin/env python3
"""First-day views of each film next to the hours since the film before it.

Usage: python3 -I tools/monitor/first_day.py
The pattern it shows (less than 48 hours = weak) did not hold on 652 other channels: see research/what-moves-views.md. It is a list, not a rule.
Reads tracker/publish-times.csv (add a row for every new film, time from the channel feed)
and tracker/public-stats.csv (public counters, read every two hours; values between two readings are interpolated).
"""
import csv
import datetime as D
from pathlib import Path

T = Path(__file__).resolve().parents[2] / 'tracker'
H = D.timedelta(hours=1)
films = [(int(r['number']), r['video_id'], D.datetime.fromisoformat(r['published_utc']))
         for r in csv.DictReader(open(T / 'publish-times.csv', encoding='utf8', newline=''))]
series, title = {}, {}
for r in csv.DictReader(open(T / 'public-stats.csv', encoding='utf8', newline='')):
    try:
        series.setdefault(r['video_id'], []).append((D.datetime.fromisoformat(r['time_utc']), int(r['views'])))
        title[r['video_id']] = r['title']
    except ValueError:
        pass


def at(vid, when):
    s = sorted(series.get(vid, []))
    before, after = [x for x in s if x[0] <= when], [x for x in s if x[0] >= when]
    if not after:
        return None
    if not before:
        return 0
    b, a = before[-1], after[0]
    return b[1] if a[0] == b[0] else b[1] + (a[1] - b[1]) * ((when - b[0]) / (a[0] - b[0]))


def show(v):
    return '-' if v is None else f'{round(v):,}'


print('film  hours after    views in    views in   the film before,       title')
print('      the last one   24 hours    48 hours   24 h until this one')
long_gap, short_gap = [], []
for (pn, pv, pt), (n, v, t) in zip(films, films[1:]):
    if n - pn != 1:
        continue
    gap, day = (t - pt) / H, at(v, t + 24 * H)
    old = (at(pv, t) or 0) - (at(pv, t - 24 * H) or 0)
    print(f'{n:4}  {gap:11.1f}  {show(day):>9}  {show(at(v, t + 48 * H)):>9}  {show(old):>13}        {title.get(v, "?")[:58]}')
    if n >= 6 and day is not None:
        (long_gap if gap >= 48 else short_gap).append((round(day), n))
for name, g in (('48 hours or more', long_gap), ('less than 48 hours', short_gap)):
    if g:
        print(f'From film 6 on, {name}: {len(g)} films, first day {min(g)[0]:,} to {max(g)[0]:,}  (films {", ".join(str(n) for _, n in sorted(g, key=lambda x: x[1]))})')

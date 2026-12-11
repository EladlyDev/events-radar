#!/usr/bin/env python3
"""Builds the static "AI & Tech Events" site from public Luma listings, read with the Luma Events Monitor Actor on Apify.

Usage: APIFY_TOKEN=... python3 build.py   -> writes docs/ (served by GitHub Pages)
"""
from __future__ import annotations

import html
import json
import os
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = 'https://eladlydev.github.io/events-radar'
ACTOR = 'https://apify.com/eladlydev/luma-events-monitor'
CITIES = {  # slug on Luma -> (name, url slug on this site)
    'sf': ('San Francisco', 'san-francisco'), 'nyc': ('New York', 'new-york'), 'london': ('London', 'london'),
    'la': ('Los Angeles', 'los-angeles'), 'berlin': ('Berlin', 'berlin'), 'paris': ('Paris', 'paris'),
    'singapore': ('Singapore', 'singapore'), 'toronto': ('Toronto', 'toronto'), 'tokyo': ('Tokyo', 'tokyo'),
    'amsterdam': ('Amsterdam', 'amsterdam'), 'seattle': ('Seattle', 'seattle'), 'boston': ('Boston', 'boston'),
    'austin': ('Austin', 'austin'), 'chicago': ('Chicago', 'chicago'), 'dubai': ('Dubai', 'dubai'),
    'bengaluru': ('Bengaluru', 'bengaluru'), 'sydney': ('Sydney', 'sydney'), 'munich': ('Munich', 'munich'),
    'zurich': ('Zurich', 'zurich'), 'barcelona': ('Barcelona', 'barcelona'), 'lisbon': ('Lisbon', 'lisbon'),
    'tel-aviv': ('Tel Aviv', 'tel-aviv'), 'dc': ('Washington, DC', 'washington-dc'), 'miami': ('Miami', 'miami'),
}
INDEXNOW_KEY = 'ce38e82e2fc0e8ce6505edab362d94a8'  # public by design: IndexNow verifies it from the site
DAYS = 21
OUT = Path(__file__).parent / 'docs'
CSS = """
:root{--bg:#fbfaf8;--card:#fff;--ink:#1c1b22;--mut:#6b6875;--line:#e8e5ef;--acc:#6236d6;--tag:#f1ecfd}
@media(prefers-color-scheme:dark){:root{--bg:#131218;--card:#1c1b23;--ink:#eeecf4;--mut:#a09cae;--line:#2c2a36;--acc:#a98bff;--tag:#2a2440}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:860px;margin:0 auto;padding:28px 18px 60px}a{color:var(--acc)}h1{font-size:1.9rem;line-height:1.2;margin:.2em 0 .3em}
h2{font-size:1.05rem;margin:2em 0 .6em;color:var(--mut);font-weight:600;border-bottom:1px solid var(--line);padding-bottom:.3em}
.lead{color:var(--mut);margin:0 0 1em}.nav{font-size:.9rem;margin-bottom:1.2em}.nav a{text-decoration:none}
.ev{display:flex;gap:14px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:8px 0}
.t{flex:0 0 74px;color:var(--mut);font-size:.9rem;font-variant-numeric:tabular-nums;padding-top:2px}
.ev h3{margin:0;font-size:1.02rem;font-weight:600}.ev h3 a{color:var(--ink);text-decoration:none}.ev h3 a:hover{color:var(--acc)}
.m{color:var(--mut);font-size:.9rem;margin-top:2px}.tag{display:inline-block;background:var(--tag);color:var(--acc);border-radius:99px;padding:0 8px;font-size:.78rem;margin-right:6px}
.cities{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;padding:0;list-style:none}
.cities a{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;text-decoration:none;color:var(--ink);font-weight:600}
.cities span{display:block;color:var(--mut);font-weight:400;font-size:.88rem}
.cta{background:var(--tag);border-radius:12px;padding:14px 16px;margin:2em 0 1em}.cta p{margin:.2em 0}
footer{color:var(--mut);font-size:.85rem;margin-top:2.5em;border-top:1px solid var(--line);padding-top:1em}
"""


def fetch() -> list[dict]:
    body = {'sources': [f'https://luma.com/{s}' for s in CITIES], 'topics': ['ai', 'tech'], 'startsWithinDays': DAYS,
            'maxEventsPerSource': 80, 'monitorName': 'events-radar-site', 'maxConcurrency': 4}
    req = urllib.request.Request('https://api.apify.com/v2/acts/eladlydev~luma-events-monitor/run-sync-get-dataset-items?timeout=280',
                                 data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'Authorization': f"Bearer {os.environ['APIFY_TOKEN']}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)


def e(s) -> str:
    return html.escape(str(s or ''), quote=True)


def page(path: str, title: str, desc: str, body: str, ld: dict | None = None) -> None:
    url = f'{BASE}/{path}'
    doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="{url}">
<link rel="alternate" type="application/rss+xml" title="{e(title)}" href="{url}feed.xml">
<style>{CSS}</style>{'<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace('</', '<\\/') + '</script>' if ld else ''}
</head><body><main>{body}
<footer>Independent listing, not affiliated with Luma. Events come from public pages on <a href="https://luma.com/discover" rel="nofollow">luma.com</a> and belong to their organizers; always check the event page for the latest details.
Updated daily with <a href="{ACTOR}">Luma Events Monitor</a> on Apify, by <a href="https://apify.com/eladlydev">EladlyDev</a>. See also: <a href="https://eladlydev.github.io/ai-jobs-radar/">AI Jobs Radar</a> (open jobs at 130 AI and tech companies) and <a href="https://eladlydev.github.io/b2b-ads-radar/">B2B Ads Radar</a> (LinkedIn ads from 50 software brands). Also: <a href="https://eladlydev.github.io/shopify-app-radar/">Shopify App Radar</a> (ratings and complaints of popular Shopify apps).</footer></main></body></html>"""
    f = OUT / path / 'index.html'
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc, encoding='utf-8')


def cta(city: str | None = None) -> str:
    where = f'{city} or any other city' if city else 'any city, topic or organizer'
    return f"""<div class="cta"><p><strong>Want these events as data, or an alert when a new one is listed?</strong></p>
<p>This page is built with <a href="{ACTOR}">Luma Events Monitor</a>. Run it for {e(where)} and get JSON, CSV or Excel, or schedule it and send only newly listed events to Slack, email or Google Sheets. No login needed; a typical run costs a few cents.</p></div>"""


def event_html(r: dict, tz: ZoneInfo) -> str:
    start = datetime.fromisoformat(r['startAt'].replace('Z', '+00:00')).astimezone(tz)
    where = r.get('venue') or r.get('neighborhood') or r.get('city') or ''
    price = 'Free' if r.get('isFree') else (f"{r['price']:g} {r.get('currency') or ''}".strip() if r.get('price') else 'Paid')
    tags = f'<span class="tag">{e(price)}</span>' + ('<span class="tag">Sold out</span>' if r.get('isSoldOut') else '') + \
           ('<span class="tag">Approval needed</span>' if r.get('requiresApproval') and not r.get('isSoldOut') else '')
    by = f" · by {e(r['organizer'])}" if r.get('organizer') else ''
    return f"""<div class="ev"><div class="t">{start.strftime('%H:%M')}</div><div><h3><a href="{e(r['url'])}" rel="nofollow noopener">{e(r['name'])}</a></h3>
<div class="m">{e(where)}{by}</div><div class="m">{tags}</div></div></div>"""


def ld_events(rows: list[dict]) -> dict:
    items = []
    for i, r in enumerate(rows[:60]):
        ev = {'@type': 'Event', 'name': r['name'], 'startDate': r['startAt'], 'url': r['url'],
              'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
              'location': {'@type': 'Place', 'name': r.get('venue') or r.get('neighborhood') or r.get('city') or 'See event page',
                           'address': {'@type': 'PostalAddress', 'addressLocality': r.get('city'), 'addressRegion': r.get('region'), 'addressCountry': r.get('countryCode')}}}
        if r.get('endAt'):
            ev['endDate'] = r['endAt']
        if r.get('coverImage'):
            ev['image'] = r['coverImage']
        if r.get('organizer'):
            ev['organizer'] = {'@type': 'Organization', 'name': r['organizer'], **({'url': r['organizerUrl']} if r.get('organizerUrl') else {})}
        if r.get('isFree'):
            ev['isAccessibleForFree'] = True
        items.append({'@type': 'ListItem', 'position': i + 1, 'item': ev})
    return {'@context': 'https://schema.org', '@type': 'ItemList', 'itemListElement': items}


def rss(path: str, title: str, rows: list[dict]) -> None:
    its = ''.join(f"<item><title>{e(r['name'])}</title><link>{e(r['url'])}</link><guid isPermaLink=\"false\">{e(r['eventId'])}</guid>"
                  f"<description>{e(r['startAt'][:16].replace('T', ' '))} UTC · {e(r.get('venue') or r.get('neighborhood') or r.get('city') or '')} · {e(r.get('organizer') or '')}</description></item>"
                  for r in rows[:100])
    (OUT / path / 'feed.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{e(title)}</title>'
                                         f'<link>{BASE}/{path}</link><description>{e(title)}</description>{its}</channel></rss>', encoding='utf-8')


def main() -> None:
    rows = fetch()
    by_city: dict[str, dict[str, dict]] = defaultdict(dict)
    names = {v[0]: k for k, v in CITIES.items()}
    for r in rows:
        city = (r.get('source') or '').split(' / ')[0]
        if city in names and r.get('startAt') and r.get('name'):
            by_city[names[city]].setdefault(r['eventId'], r)
    today = datetime.now(timezone.utc)
    stamp = today.strftime('%B %-d, %Y')
    OUT.mkdir(exist_ok=True)
    (OUT / '.nojekyll').write_text('')
    cards, urls = [], [f'{BASE}/']
    for slug, (name, path) in CITIES.items():
        evs = sorted(by_city.get(slug, {}).values(), key=lambda r: r['startAt'])
        if not evs:
            continue
        tz = ZoneInfo(evs[0].get('timezone') or 'UTC')
        days: dict[str, list[dict]] = defaultdict(list)
        for r in evs:
            days[datetime.fromisoformat(r['startAt'].replace('Z', '+00:00')).astimezone(tz).strftime('%A, %B %-d')].append(r)
        free = sum(1 for r in evs if r.get('isFree'))
        body = f"""<div class="nav"><a href="../">← All cities</a></div><h1>AI &amp; Tech Events in {e(name)}</h1>
<p class="lead">{len(evs)} upcoming AI and tech events, meetups and hackathons in {e(name)} over the next {DAYS // 7} weeks ({free} free). Times are local. Updated {stamp}. <a href="feed.xml">RSS feed</a></p>"""
        body += ''.join(f'<h2>{e(d)}</h2>' + ''.join(event_html(r, tz) for r in rs) for d, rs in days.items()) + cta(name)
        title = f'AI & Tech Events in {name} This Week: Meetups, Hackathons, Talks'
        page(f'{path}/', title, f'{len(evs)} upcoming AI and tech events in {name}: meetups, hackathons, demo nights and talks with dates, venues and prices. Updated daily.', body, ld_events(evs))
        rss(f'{path}/', f'AI & Tech Events in {name}', evs)
        cards.append(f'<li><a href="{path}/">{e(name)}<span>{len(evs)} events · {free} free</span></a></li>')
        urls.append(f'{BASE}/{path}/')
    total = sum(len(v) for v in by_city.values())
    body = f"""<h1>AI &amp; Tech Events Radar</h1><p class="lead">{total} upcoming AI and tech events, meetups and hackathons in {len(cards)} cities, refreshed every day from public Luma listings. Pick a city. Updated {stamp}.</p>
<ul class="cities">{''.join(cards)}</ul>{cta()}"""
    page('', 'AI & Tech Events Radar: Meetups and Hackathons in ' + str(len(cards)) + ' Cities, Updated Daily', f'{total} upcoming AI and tech events in {len(cards)} cities: San Francisco, New York, London, Berlin, Singapore and more. Dates, venues, prices. Updated daily.', body)
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' +
                                     ''.join(f'<url><loc>{u}</loc><lastmod>{today:%Y-%m-%d}</lastmod><changefreq>daily</changefreq></url>' for u in urls) + '</urlset>')
    (OUT / f'{INDEXNOW_KEY}.txt').write_text(INDEXNOW_KEY)
    (OUT / 'urls.json').write_text(json.dumps(urls))
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    print(f'{total} events, {len(cards)} city pages')


if __name__ == '__main__':
    main()

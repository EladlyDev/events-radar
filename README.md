# AI & Tech Events Radar

A small static site that lists upcoming AI and tech events, meetups and hackathons in 24 cities, refreshed every day:
**https://eladlydev.github.io/events-radar/**

Each city page has an RSS feed (`/<city>/feed.xml`) and schema.org event data.

## How it works

`build.py` runs the [Luma Events Monitor](https://apify.com/eladlydev/luma-events-monitor) Actor on Apify once for all cities (topics AI and Tech, next 3 weeks), then writes plain HTML into `docs/`, which GitHub Pages serves. No framework, standard library only.

```bash
APIFY_TOKEN=... python3 build.py
```

Want another city or topic, or the same data as JSON/CSV with alerts for newly listed events? Run the Actor yourself: it takes any Luma city page or organizer calendar.

Independent project, not affiliated with Luma. Events come from public listings and belong to their organizers.

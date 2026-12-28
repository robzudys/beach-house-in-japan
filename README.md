# Japan beach house map

Google Maps site of shortlisted surf and dive houses in Japan. Each pin shows the purchase price and the all-in cost (price + about 8% buying costs + renovation estimate, ¥162 per US$; budget $150k all-in per house).

- `listings.json` – the data behind the pins (updated daily at 3 PM Manila time). Every house needs `found`: the day we first came across it (`YYYY-MM-DD`, Manila time), not the agent's listing date. Set it once and never change it. `added` is the day its pin went on the map
- Deleting: the map's "Delete this house from my map" button stores the house id in the browser (`localStorage.bhj_deleted`). The daily update reads that list in the owner's Chrome and sets `"deleted": "YYYY-MM-DD"` on those records. A record with `deleted` is hidden everywhere, is not rechecked and must never be added again (match new finds against its `links`). Never remove the record itself
- Interesting: the map's Interesting button stores changes in the browser (`localStorage.bhj_interesting` = `{"add":[ids],"remove":[ids]}`). The daily update reads it in the owner's Chrome and sets `"interesting": true` on the added records and removes the field from the removed ones
- New: a house shows the New tag until the owner opens its original listing from the popup. Opened ids are kept in the browser (`localStorage.bhj_seen`, an array of ids); the daily update sets `"seen": true` on those records. A newly added record has no `seen` field
- `plus.json` – the extra blocks on each card (why this price, costs, hazards, deal-breaker checklist, price check, traffic, when away), keyed by house id. Never edit it by hand: change `tools/notes.txt` (one line per house) and run `python3 tools/enrich.py`. **After every update of `listings.json`:** 1) add a line to `tools/notes.txt` for each new house, 2) run `python3 tools/hazard.py` (looks up tsunami, surge, flood and landslide maps for new or moved pins; needs Pillow and access to disaportaldata.gsi.go.jp and cyberjapandata.gsi.go.jp), 3) run `python3 tools/enrich.py`, which also records price changes and names any house without a line
- My progress and compare: kept only in the browser (`localStorage.bhj_progress`, `localStorage.bhj_compare`). This repository is public, so never copy them into it
- `config.js` – Google Maps API key
- `houses.kml` – the same pins for Google My Maps
- `tools/` – scripts that rebuild the data from the research report

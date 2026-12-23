# Japan beach house map

Google Maps site of shortlisted surf and dive houses in Japan. Each pin shows the purchase price and the all-in cost (price + about 8% buying costs + renovation estimate, ¥162 per US$; budget $150k all-in per house).

- `listings.json` – the data behind the pins (updated daily at 3 PM Manila time). Every house needs `found`: the day we first came across it (`YYYY-MM-DD`, Manila time), not the agent's listing date. Set it once and never change it. `added` is the day its pin went on the map
- Deleting: the map's "Delete this house from my map" button stores the house id in the browser (`localStorage.bhj_deleted`). The daily update reads that list in the owner's Chrome and sets `"deleted": "YYYY-MM-DD"` on those records. A record with `deleted` is hidden everywhere, is not rechecked and must never be added again (match new finds against its `links`). Never remove the record itself
- Interesting: the map's Interesting button stores changes in the browser (`localStorage.bhj_interesting` = `{"add":[ids],"remove":[ids]}`). The daily update reads it in the owner's Chrome and sets `"interesting": true` on the added records and removes the field from the removed ones
- New: a house shows the New tag until the owner opens its original listing from the popup. Opened ids are kept in the browser (`localStorage.bhj_seen`, an array of ids); the daily update sets `"seen": true` on those records. A newly added record has no `seen` field
- `config.js` – Google Maps API key
- `houses.kml` – the same pins for Google My Maps
- `tools/` – scripts that rebuild the data from the research report

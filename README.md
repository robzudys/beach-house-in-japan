# Japan beach house map

Google Maps site of shortlisted surf and dive houses in Japan. Each pin shows the purchase price and the all-in cost (price + about 8% buying costs + renovation estimate, ¥162 per US$; budget $150k all-in per house).

- `listings.json` – the data behind the pins (updated daily at 3 PM Manila time). Every house needs `found`: the day we first came across it (`YYYY-MM-DD`, Manila time), not the agent's listing date. Set it once and never change it. `added` is the day its pin went on the map
- `config.js` – Google Maps API key
- `houses.kml` – the same pins for Google My Maps
- `tools/` – scripts that rebuild the data from the research report

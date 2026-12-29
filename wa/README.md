# Western Australia coast house map

Live page: https://robzudys.github.io/beach-house-in-japan/wa/

A copy of the Japan beach-house map in the parent folder, adapted for a large family house with a private pool on the WA coast. Budget: 600,000 euros all-in, A$984,720 at the 24 Dec 2026 rate. It uses the same Google Maps key (`../config.js`). Nothing in this folder touches the Japan or Canary pages, and nothing outside this folder may be changed for WA.

## Files

- `index.html`: the page, adapted from `canary/index.html` and edited directly.
- `listings.json`: one record per house, the source of truth. Prices in A$; `fx_usd_per_aud` is the rate for the US dollars in brackets.
- `plus.json`: summary, costs, checklist, price check, traffic, climate and hazards. Built by `python3 wa/tools/enrich.py` from `listings.json`, `tools/notes.txt` (one hand-written line per house) and `tools/data/hazard.json`.
- `areas/`: the area guides, one page per area, a list of all guides and a "WA basics" page. The text is in `areas/data/<area>.json` and `areas/data/_basics.html`. Never edit the `.html` pages by hand: run `python3 wa/tools/areas_build.py`. A new house gets the guide of the nearest known house (up to 20 km) by itself. When the script or the guide list names a house without a guide, it is in a new area: write `areas/data/<area>.json` with sources (copy the keys of an existing one), add its name to `areas/data/_order.json` and run the script.
- `tools/price.py`: changes one price and everything that depends on it.
- `tools/money.py`: duty table, all-in formula, US dollar brackets.
- `tools/official_check.js`: exact plot position and hazards from the state map server. Run it in a browser tab on https://services.slip.wa.gov.au/ (the container cannot reach it).
- `tools/build.py`, `tools/data.js`, the text files in `tools/data/`: the first build (28 Dec 2026). Do not run build.py again: it overwrites later edits. `data/schools.txt` and `data/routes.txt` are handy for the scores and distances of nearby places.

## Rules for every house

- Private pool required. All-in = price + transfer duty for a local buyer + A$4,000. Highest price about A$940,000.
- Every card has the same fields: Price / all-in, Building, Pool, Beach, Sea view, Living there, School, Hospital, Shops, Surf, Dive, Water, Visibility, Best dive months, Dive shops, Rental, Risk, Agent, and a link to the live advert. Unknown means "not confirmed".
- No home internet (fibre, NBN, speed) on cards, checklists or guides: the owner does not need it.
- Every amount is `A$x ($y)`, US dollars in brackets. No euros on the page.
- `category`, set only after looking at every advert photo: `beachfront` (at most a road between), `seaview` (open), `seaview_partial` (say what blocks it), `beachwalk` (ocean beach within 1.0 km on foot, no sea view), `over` (standout above the budget), or `null` (the page then colours it by all-in price).
- `found` is the day we found the advert and never changes. `status_code` is `live` or `gone`. IDs are never reused.
- `lat` and `lng` are the exact plot, looked up by address with `official_check.js`. Never guess a pin.
- Schools carry a SchoolRank 2026 score (unofficial, 50 = national average). Hospitals and shops carry the Google rating and number of reviews. Distances are by road.
- Marks made in the browser (Delete, Interesting, seen, progress) are stored in that browser under `wam_deleted`, `wam_interesting` ({add, remove}), `wam_seen`, `wam_progress`, `wam_compare`. The daily update copies the first three into `listings.json` as `deleted`, `interesting`, `seen`. Progress and notes are private and are never copied.

This repository is public: no personal details in these files.

## Sources (28 Dec 2026)

- view.com.au: readable. Suburb lists accept `?keywords=Pool%20(Inground)`; from a loaded page the other lists can be fetched, adverts open by normal navigation. Photos load on the map.
- REIWA: listings and suburb pages open with a page fetcher (about 100 an hour). Bot check in a browser. No pool filter.
- Local agents' own sites: readable one by one. Ray White Jurien Bay and Jurien Bay Realty had no pool house.
- Not readable: realestate.com.au, Domain, realty.com.au, Soho, LJ Hooker and Ray White search, Nestoria. Harcourts, The Agency and Mitula ignore the pool filter.
- Never solve or go around a bot check. Wait a few minutes, try again, then use another source.
- Driving and walking distances: Valhalla, `https://valhalla1.openstreetmap.de/sources_to_targets`, from a browser (at most 100 pairs a call). Coordinates of schools, shops and beaches: Overpass, `https://overpass-api.de/api/interpreter`, from the same tab.

## Looked at and left out (28 Dec 2026)

19 Ochre (no pool); 65 Linksman, Yanchep (under offer); 15 Steamer, Heathridge (from a million); 84 June, 9 Ganfield, 21 Mercury, 4 Askew (A$945,000 to A$949,000 and no better than cheaper ones); 53B Brede (198 m² plot); 16 Seabird, Craigie (118 m², one bathroom); 10 Travers, 11 Doreen, 15 Wakefield (one bathroom); 88 Brockway, Gelorup (2 ha, no price); Port Hedland, Baldivis, Carramar (poor fit or inland).
No pool house in budget found in Kalbarri, Jurien Bay, Cervantes, Green Head, Dongara, Lancelin, Albany, Denmark, Bremer Bay, Hopetoun, Esperance, Busselton, Dunsborough, Margaret River, Exmouth, Carnarvon or Denham. No beachfront pool house in budget found anywhere.

Daily run, 29 Dec 2026: 3,055 houses in 30 coastal councils on view.com.au screened. Left out: 23 Conkerberry, Cable Beach (A$960,000) and 35 Stuart Road, Moresby (A$950,000), all-in over budget; 72 Petherick, East Bunbury (one bathroom, pool needs restoring); 31 Wisteria, Edgewater (from A$949,000); inland Wellard, Leda, Parmelia, Baldivis, Atwell, Success, Yangebup, Banksia Grove, Warwick, Balga and Pinjarra. No pool in the advert: 23 Chesapeake, 11 Sorelle, 13 Riviera Vista, 4 Georgina, 4 Sevilla and 10 Shore Lane (Port Kennedy), 14 Twilight Ridge and 15 Lacrosse Vista (Secret Harbour), and the Ray White Geraldton houses in Drummond Cove, Beresford, Wandina and Quarry Street. To check again: 28 Lombadina Parade, Secret Harbour (pool, 189 m², no price, only an 11 December copy could be read).

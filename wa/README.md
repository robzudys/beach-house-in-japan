# Western Australia coast house map

Live page: https://robzudys.github.io/beach-house-in-japan/wa/

A copy of the Japan beach-house map in the parent folder, adapted for a large family house with a private pool on the WA coast. Limit since 29 Dec 2026: US$1,000,000 all-in, A$1,534,448 at 0.6517. The first budget was 600,000 euros all-in, A$984,720; houses above it get their own "Higher budget" group on the map. It uses the same Google Maps key (`../config.js`). Nothing in this folder touches the Japan or Canary pages, and nothing outside this folder may be changed for WA.

## Files

- `index.html`: the page, adapted from `canary/index.html` and edited directly.
- `listings.json`: one record per house, the source of truth. Prices in A$; `fx_usd_per_aud` is the rate for the US dollars in brackets.
- `plus.json`: summary, costs, checklist, price check, traffic, climate and hazards. Built by `python3 wa/tools/enrich.py` from `listings.json`, `tools/notes.txt` (one hand-written line per house) and `tools/data/hazard.json`.
- `areas/`: the area guides, one page per area, a list of all guides and a "WA basics" page. The text is in `areas/data/<area>.json` and `areas/data/_basics.html`. Never edit the `.html` pages by hand: run `python3 wa/tools/areas_build.py`. A new house gets the guide of the nearest known house (up to 20 km) by itself. When the script or the guide list names a house without a guide, it is in a new area: write `areas/data/<area>.json` with sources (copy the keys of an existing one), add its name to `areas/data/_order.json` and run the script.
- `tools/price.py`: changes one price and everything that depends on it.
- `tools/money.py`: duty table, all-in formula, US dollar brackets.
- `tools/crime.py`: writes the Crime field of every house from `tools/data/crime.json` and names suburbs without figures. The guides use the same data. `tools/crime_query.js` reads a new suburb or a new year from the police report.
- `tools/official_check.js`: exact plot position and hazards from the state map server. Run it in a browser tab on https://services.slip.wa.gov.au/ (the container cannot reach it).
- `tools/build.py`, `tools/data.js`, the text files in `tools/data/`: the first build (28 Dec 2026). Do not run build.py again: it overwrites later edits. `data/schools.txt` and `data/routes.txt` are handy for the scores and distances of nearby places.

## Rules for every house

- Private pool required. All-in = price + transfer duty for a local buyer + A$4,000. Highest price about A$1,463,000 (about A$940,000 for the first budget). The page puts every house with an all-in cost above `budget1_aud_allin` in the purple "Higher budget" group by itself.
- Every card has the same fields: Price / all-in, Building, Pool, Beach, Sea view, Living there, Crime, School, Hospital, Shops, Surf, Dive, Water, Visibility, Best dive months, Dive shops, Rental, Risk, Agent, and a link to the live advert. Unknown means "not confirmed".
- Crime is information only: never a filter, a ranking rule or a reason to leave a house out. Figures are WA Police offences by suburb for the last full year (July to June) and residents from the 2021 census.
- No home internet (fibre, NBN, speed) on cards, checklists or guides: the owner does not need it.
- Every amount is `A$x ($y)`, US dollars in brackets. No euros on the page.
- `category`, set only after looking at every advert photo: `beachfront` (at most a road between), `seaview` (open), `seaview_partial` (say what blocks it), `beachwalk` (ocean beach within 1.0 km on foot, no sea view), or `null` (the page then colours it by all-in price).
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
- Crime by suburb: the WA Police report linked from https://www.wa.gov.au/organisation/western-australia-police-force/crime-statistics (built-in browser). A new full year is published around August.
- Never solve or go around a bot check. Wait a few minutes, try again, then use another source.
- Driving and walking distances: Valhalla, `https://valhalla1.openstreetmap.de/sources_to_targets`, from a browser (at most 100 pairs a call). Coordinates of schools, shops and beaches: Overpass, `https://overpass-api.de/api/interpreter`, from the same tab.

## Looked at and left out (28 Dec 2026)

19 Ochre (no pool); 65 Linksman, Yanchep (under offer); 15 Steamer, Heathridge (from a million); 84 June, 9 Ganfield, 21 Mercury, 4 Askew (A$945,000 to A$949,000 and no better than cheaper ones); 53B Brede (198 m² plot); 16 Seabird, Craigie (118 m², one bathroom); 10 Travers, 11 Doreen, 15 Wakefield (one bathroom); 88 Brockway, Gelorup (2 ha, no price); Port Hedland, Baldivis, Carramar (poor fit or inland).
No pool house in budget found in Kalbarri, Jurien Bay, Cervantes, Green Head, Dongara, Lancelin, Albany, Denmark, Bremer Bay, Hopetoun, Esperance, Busselton, Dunsborough, Margaret River, Exmouth, Carnarvon or Denham. No beachfront pool house in budget found anywhere.

Daily run, 29 Dec 2026: 3,055 houses in 30 coastal councils on view.com.au screened. Left out: 23 Conkerberry, Cable Beach (A$960,000) and 35 Stuart Road, Moresby (A$950,000), all-in over budget; 72 Petherick, East Bunbury (one bathroom, pool needs restoring); 31 Wisteria, Edgewater (from A$949,000); inland Wellard, Leda, Parmelia, Baldivis, Atwell, Success, Yangebup, Banksia Grove, Warwick, Balga and Pinjarra. No pool in the advert: 23 Chesapeake, 11 Sorelle, 13 Riviera Vista, 4 Georgina, 4 Sevilla and 10 Shore Lane (Port Kennedy), 14 Twilight Ridge and 15 Lacrosse Vista (Secret Harbour), and the Ray White Geraldton houses in Drummond Cove, Beresford, Wandina and Quarry Street. To check again: 28 Lombadina Parade, Secret Harbour (pool, 189 m², no price, only an 11 December copy could be read).

## Search up to US$1,000,000 (29 Dec 2026)

41 coastal councils on view.com.au: 3,872 houses listed, 1,900 active with 4 or more bedrooms, 1,035 adverts read. 30 houses added (68 to 97). No beachfront house with a private pool found in range.
Sold, under offer or under contract: 4 Seeana Pass, Halls Head; 15 Barrgana, Cable Beach; 65 Bluestone, Secret Harbour; 4 Rawlins, Rockingham; 11 Shelduck, Djugun. Off the market: 22 Honeymyrtle, Halls Head. Did not fit: 40 Winter View, Dawesville (shared pools); 4 Askew, Geraldton (114 m², one bathroom); 17 Eleanor, Cable Beach (let to the government until 2028).
Above the limit: 58 Dorado Beach, 22 Dundee, 39 Andros, 182 Delgado, 3 Bannon, 11 McPharlin, 19 Windward, 25 Mullaloo Drive. No price and probably above it: Hillarys, Marmion, Ocean Reef, Jindalee and Duncraig homes.
Inland, estuary or acreage: 30 Portofino, 48 Silverton, 36 Lucy Victoria, 83 Pearce, 9 Ganfield, 21 Mercury, 3 Belinda, 5 Balliol College, 10 Sanders, 6 Harding, 748 Ocean Farm, 49 Collier, 7 Nutmeg, 4 Taurus, and inland Perth suburbs. Other reasons: 7 Oregon (above-ground pool), 8A Holywell (266 m² plot), 15 Hall, Exmouth (one bathroom), 93 Sutherland, Port Hedland (3 bedrooms), adverts with only room for a pool. Second choice in their suburb: 5 Boreas, 16 Jasper, 31 Wisteria, 70 Dorado, 1 Otago, 39 Craigie Drive, 2 Demco, 67 Herbert, 37 Kapang, 23 Conkerberry.

Daily run, 30 Dec 2026: view.com.au lists of 47 suburbs and 36 coastal councils (4 or more bedrooms, plus the pool filter in the six largest councils). Added 98. Left out: 18 Marlborough, Quinns Rocks (pool, 457 m², set date sale: the site's own price field says A$1,700,000, above the limit). No pool in the advert: 7 Selene and 73 Ronsard, San Remo; 9 Lugger, 25 Cave and 35 Starboard, Yanchep; 13 Cypress, 11 Troon and 3 Naruo, Dunsborough; 88 Bellimos and 3 Thelma, Wandina; 4 Argosy, Falcon; 9 Katanning and 19 Wallaby, Dawesville; 27 Howden, Alkimos; 31 Allnutt, Augusta; 11 Wooderson, Spencer Park (Albany); 90 Native Dog Beach, Bremer Bay.
Ray White Geraldton: 17 Silvery Wave (Wandina), 305 Sutcliffe (Waggrakine), 32 Mark (Beresford) and 40 Spinnaker (Drummond Cove) name no pool.
Daily run, 31 Dec 2026: same lists. 58 cut from A$629,000 to offers from A$599,000. 13, 15 and 16 (Warnbro) could only be read as stored copies: check again. Nothing added. Left out although they have a pool: 59 Silverton Crescent, Erskine (from A$1,299,000, 2,000 m² plot, estuary side, like 48 Silverton); 4 Carbine Way, Lake Coogee (no price in the advert, the site's own price field says A$1,450,000, inland of Coogee; it would need a new area guide). No pool in the advert: 4 Sunset View, 28 Abrolhos and 6 Marine, Wannanup; 4 Park Way, Dawesville; 171 Shenton, Beachlands; 17 Fulvous, Eglinton; 9 Conservation, Erskine; 4 Halyard, Waikiki; 37 Riaza, Port Kennedy; 12 McLeod, Mira Mar; 19 Parry, Fremantle; 81 Caledonia, Herron.
Daily run, 1 Jan 2027: no price changes. Added 99 to 104, all older adverts that the earlier searches missed: the pool filter of the council lists (`?keywords=Pool%20(Inground)`) showed them. Check that filtered list against `listings.json` and this page on every run. 15 Moreton: live on REIWA, off the market on RateMyAgent. Left out with a pool: 7 Gibraltar, Mindarie (from A$1,490,000), 37 Nutbush, Falcon and 7 Limetree, Mindarie (above the limit); 3 Swimmer, 51 Vitrinella, 30 Pandora and 17 Windjammer, Jindalee (no figure, probably above it); 33 Broadmoor, Currambine, 6 Appletree, Woodvale, 114 Hawker, Yalyalup, 12 Sussex, Spearwood, 21 Turramurra and 46 Cockman, Greenwood, 52 Macquarie, Padbury (inland). No pool in the advert: 71 Petherick, East Bunbury; 3 Panamuna, Falcon; 11 Arrow and 120 Tiffany, Dalyellup; 12 Seamill, Kinross; 23 Coodanup, Dudley Park; 10 Durham, Dawesville (only room for one).
Daily run, 2 Jan 2027: no price changes. Added 105 and 106, older adverts whose pool is only in the text: the pool filter does not show them. Every 4-bedroom advert in Dawesville, Wannanup and Falcon within the limit was opened (the other suburbs were not done this way). Worth doing one area at a time on later runs. REIWA can serve old stored copies, so look at the date on the page: the copy for 15 Moreton is from 14 October and for 13 Herlihy from 23 December. Left out with a pool: 1 Bailey, Nickol, 3 Edney, Pegs Creek and 23 Emma, Bulgarra (Karratha: extreme heat, cyclones, mining town). Shared pool only: 3 Autumn Glen, 3 Winter View and 4 Sunflower, Dawesville, 9 Marigold, Falcon. No pool in the advert: 6 Tocoma, Meadow Springs; 23 Neslite, Dalyellup; 22 Apostlebird, Erskine; 5 Casina, Jindalee; 215B Abbett, Scarborough; 3/60 Sutton, Mandurah; 28 Endeavour and 42 Ferguson, Wannanup.
How to read the lists: `/for-sale/wa/in-<suburb>-<postcode>/4-bedrooms/?page=N` and `/for-sale/wa/in-<council>-council/4-bedrooms/?page=N` hold price, status, dates and position for 25 houses a page, at most 9 pages (later pages repeat page 1). One pass checks every known advert and shows new ones by `createdAt`. A plain fetch of an advert page gets a bot check: open adverts by normal navigation.

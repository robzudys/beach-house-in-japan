# Canary Islands house map

Live page: https://robzudys.github.io/beach-house-in-japan/canary/

A copy of the Japan beach-house map in the parent folder, adapted for a family house with a pool in the Canary Islands (budget €600,000 all-in). It uses the same Google Maps key (`../config.js`). The Japan pages are not touched by anything in this folder.

## Files

- `index.html`: the page. It is generated: run `python3 canary/tools/port.py` from the repository root after the Japan `index.html` changes. The script copies the Japan page and applies the Canary changes; it stops and names any spot that no longer matches.
- `listings.json`: one record per house. This is the source of truth and the daily update edits it directly. Prices in euros; `fx_usd_per_eur` is the US dollar rate used for the amounts in brackets.
- `plus.json`: summary, costs, checklist, price check, traffic, year-round notes and hazards for each house. Built by `python3 canary/tools/enrich.py` from `listings.json`, `tools/notes.txt` (one hand-written line per house) and `tools/data/hazard.json`.
- `tools/hazard.js`: hazard lookup. The Spanish map services only answer a browser, so it is run as in-page JavaScript on the live page (see the top of the file), and its result is saved to `tools/data/hazard.json`.
- `tools/build.js`, `tools/data.js`, `tools/more.js`, `tools/routes.json`: the first build of `listings.json` (28 Dec 2026). Kept for reference; do not run it again, because it would overwrite later edits.

## Rules for every house

- Every card has the same fields: Price / all-in, Verdict, Building, Pool, Sea view, Beach, Living there, School, Hospital, Shops, Dive, Water, Visibility, Best dive months, Dive shops, Surf, Rental, Risk, Agent. Anything unknown says "not confirmed".
- `category` is the sea label, set only after looking at every advert photo: `beachfront` (beach facing, at most a road between), `seaview` (open sea view), `seaview_partial` (say what blocks it), `beachwalk` (swimmable beach within about a 10-minute walk), or `null`.
- Pool: say what the photos show (filled, empty, not shown, not built). Portal "pool" ticks are unreliable.
- All-in = price + 6.5% transfer tax on the higher of price and official reference value + about 1.07% lawyer + €5,000 notary, registry and survey + a works allowance. Every euro amount is followed by US dollars in brackets.
- `found` is the day we found the advert and never changes. `status_code` is `live` or `gone`.
- Hospital and shop lines give road distance and the Google rating with the number of reviews.
- Marks made in the browser (Delete, Interesting, seen, progress) live in that browser's local storage under `chm_deleted`, `chm_interesting`, `chm_seen`, `chm_progress`, `chm_compare`. The daily update copies them into `listings.json` so deleted houses stay off the map.

## Hazard sources

- Flood zones (sea and river, 100-year and 500-year): Spain's national flood zone map, `servicios.idee.es/wms-inspire/riesgos-naturales/inundaciones`.
- Wildfire, landslide and rockfall, volcanic risk: Canary government RiesgoMap (2014), `idecan1.grafcan.es/ServicioWMS/RIESGOMAP`.
- High wildfire-risk zones (ZARI): `idecan2.grafcan.es/ServicioWMS/ZARI`.
- Height above the sea: Open-Meteo elevation.

This repository is public: no personal details go in these files.

## Sources and how to read them (28 Dec 2026)

- thinkSPAIN: opens in a browser; same-origin fetch of advert pages works.
- yaencontre: result pages (`/venta/casas/<zone>/t-chalets/f-piscina`, then `/pag-N`) and adverts read with a page fetcher; in a browser the site often shows a bot check that clears by itself after a minute. From a loaded yaencontre page, `https://api.yaencontre.com/v1/real-estates/<id>?lang=es` gives price, previous price, status, photos (`https://media.yaencontre.com/img/photo/w630/<slug>`) and the approximate location (`address.geoLocation`; the other geoLocation in the answer is the agency's office).
- idealista: search pages cannot be read (bot check in a browser, refused to fetchers). Agency pages `https://www.idealista.com/pro/<agency>/` and their adverts can be read as text, but only one photo each, so a pool cannot be confirmed from idealista alone.
- fotocasa: result pages read as stored copies, often weeks old and without advert ids. Use them only as leads.
- Kyero: bot check in a browser; adverts read with a page fetcher.
- Looked at and rejected on 28 Dec 2026 (no own pool on the photos or in the text): Telde Los Arenales (jacuzzi only), Agüimes Vargas (space for a pool only), Valsequillo Los Almendros (shared estate pool), Antigua corner house (space for a pool only), Tafira Calle Murillo (shell to rebuild, 140 m²), Tamaraceite Los Giles (let to a tenant, no viewings).

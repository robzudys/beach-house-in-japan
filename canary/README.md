# Canary Islands house map

Google Maps site of shortlisted family houses with a pool in the Canary Islands. A copy of the Japan beach house map in the folder above, and it uses the same `config.js` (Google Maps key). Each pin shows the purchase price and the all-in cost (price + 6.5% transfer tax + about 1% lawyer + €5,000 notary, registry and survey, before works; budget €600,000 all-in including works).

- `listings.json` – the data behind the pins. Same fields as the Japan map, with `price_eur` and `allin_eur`
- Delete, Interesting and New work as on the Japan map, kept in the browser under `chm_deleted`, `chm_interesting` and `chm_seen`. There is no daily update yet, so these marks stay in the browser
- `tools/` – `node build.js` rebuilds `listings.json` from `data.js` (houses) and `routes.json` (hospital and supermarket drive times)

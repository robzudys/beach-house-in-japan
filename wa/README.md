# Western Australia house map

Google Maps site of shortlisted family houses with a private pool on the coast of Western Australia. A copy of the Canary Islands map in `../canary/`, using the same `config.js` (Google Maps key). Each pin shows the advertised price in A$ and the all-in cost in euros (price + WA transfer duty for a local buyer + about A$4,000 for settlement agent, registration and inspections, before works; budget €600,000 all-in).

- `listings.json` – the data behind the pins. Same fields as the Canary map, plus `price_aud` and `allin_aud`
- Delete, Interesting and New work as on the other maps, kept in the browser under `wam_deleted`, `wam_interesting` and `wam_seen`. There is no daily update, so these marks stay in the browser
- `tools/` – `node build.js` rebuilds `listings.json` from `data.js` (houses, exchange rate and duty formula)

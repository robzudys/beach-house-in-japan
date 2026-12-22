# Handoff, 22 Dec 2026: schools, hospitals and shops

Rob asked for this on 22 Dec and then moved the work into this project. Delete this file when it is finished.

## Done and live
- Category `seaview_partial` (yellow pins) for S3 to S7. Rob accepts partial views if they have their own colour.
- Clicking a colour in the legend shows only those houses on the map and in the list; clicking again, or "Show all", resets it.
- The house card and `tools/kml.py` already show the fields `School`, `Hospital` and `Shops` when they are filled in. No house has them yet.

## Collected
`tools/places.tsv`: nearest candidates found on Google Maps on 22 Dec for the 44 live houses, with coordinates, Google rating and review count. A blank rating means Google returned none.

## Still to do
1. Fix rough pins before calculating distances. These look several km from the village named in the listing: 2 (Sarahama), K9 (Watara), K10 (Fukae). Also check 1, 3 and K4 (the title says Sachiwaki, the pin is in Hyuga town).
2. Fill the rows marked NOT FOUND, and settle those marked "check".
3. Write `School`, `Hospital` and `Shops` for each house: name, distance, rating with review count, and source and date.
4. Correct "Living there" where it disagrees. B2: Horie Hospital is mainly psychiatric, not a general hospital.

## Reading the ratings
- Schools: Google returned no ratings. minkou.jp has parent reviews for some, usually few and old. Say "no rating found" instead of guessing.
- Hospitals: Google scores are low across Japan and often reflect waiting times. Put emergency cover and departments first.
- Ratings with fewer than about 10 reviews mean little: always show the count.

## Rules to add to the daily 3 PM task (Rob, 22 Dec)
The task prompt could only be changed from the project thread, so it still has the old rules.
- Categories: add `seaview_partial` (yellow). Open views go in `seaview`; partial views go in `seaview_partial`, with a "Sea view" field that starts "PARTIAL:" and says what blocks the view.
- Every new house needs `School` (elementary and junior high), `Hospital` (nearest with emergency cover) and `Shops` (nearest real supermarket): name, distance, rating with review count, source and date. Do not write "check the nearest supermarket and hospital" instead.

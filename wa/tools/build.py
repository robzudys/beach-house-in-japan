"""First full build of listings.json (28 Dec 2026). Kept for reference: do not run it again, it would overwrite later edits.

Inputs: data/new_houses.txt, data/old_notes.txt, data.js (the first 17 houses), data/routes.txt, data/schools.txt.
Also writes notes.txt and data/hazard.json, which enrich.py turns into plus.json.
"""
import json, os, re, subprocess
from money import BUDGET, FX, allin, dollars, price_text
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
DAY = '2026-12-28'
rd = lambda f: [l.rstrip('\n') for l in open(os.path.join(D, f), encoding='utf-8') if l.strip() and l[0] != '#']

AREA = {
 'DAL': ('Bunbury', 'B', 'Dalyellup: rated 4.3 of 5 by 5 residents on [Homely](https://www.homely.com.au/suburb-profile/dalyellup-wa-6230): parks, beach, quiet and very safe. They complain about hoon drivers on the main roads and few restaurants. Perth is about 1.4 hours or more by car.', 'Light traffic by city standards. Bussell Highway and Forrest Highway carry the holiday traffic on Fridays, Sundays and school holidays.'),
 'BUN': ('Bunbury', 'B', 'Bunbury has 3.2 of 5 from 4 residents on [Homely](https://www.homely.com.au/suburb-profile/bunbury-wa-6230): good for schools, health care, parks and the coast. They mention rising prices and drug use in places. Withers scores 2.8 from 2 residents, who like the location. Few reviews, so visit in the evening.', 'Short drives inside the city. Slow spots are around the Eelup roundabout and the highways in holiday weeks.'),
 'AUS': ('Bunbury', 'B', 'Australind has only 3 reviews on [Homely](https://www.homely.com.au/suburb-profile/australind-wa-6233), 2.3 of 5: they praise shops, schools, bushland and the inlet, and two people tell of trouble with neighbours and gossip. Too few to judge: talk to the neighbours.', 'Old Coast Road and Forrest Highway into Bunbury are busy at school and office hours. The rest is quiet.'),
 'BIN': ('Bunbury', 'B', 'Binningup is a small beach village. One review on [Homely](https://www.homely.com.au/suburb-profile/binningup-wa-6233) (4.4 of 5) praises the beach, golf course and quiet, and notes no big shops, little childcare, medical care or public transport.', 'Almost no traffic in the village. Every school, shop and doctor means a drive on Forrest Highway.'),
 'DAW': ('Mandurah', 'M', 'Dawesville scores 4.9 of 5 from 7 residents on [Homely](https://www.homely.com.au/suburb-profile/dawesville-wa-6211): safe, quiet, close to the ocean and the estuary. Shops and nightlife are limited.', 'Old Coast Road is the only way to Mandurah and slows down on summer weekends and holidays.'),
 'FAL': ('Mandurah', 'M', 'Falcon scores 3.9 of 5 from 5 residents on [Homely](https://www.homely.com.au/suburb-profile/falcon-wa-6210): beaches, estuary, friendly people and shops nearby. One says beaches and shops have become crowded.', 'Old Coast Road is slow on summer weekends and holidays, and quiet the rest of the year.'),
 'HH': ('Mandurah', 'M', 'Halls Head scores 4.6 of 5 from 3 residents on [Homely](https://www.homely.com.au/suburb-profile/halls-head-wa-6210): neighbourly and safe, with queues at the entry to the shopping centre.', 'The bridges into Mandurah are the bottleneck at school and office hours and in summer.'),
 'MAN': ('Mandurah', 'M', 'Mandurah scores 4 of 5 from 15 residents on [Homely](https://www.homely.com.au/suburb-profile/mandurah-wa-6210): beaches, foreshore, dining and a 45 to 50 minute train to Perth. Some mention crime, drugs and rude service. It varies street by street.', 'Pinjarra Road, Mandurah Terrace and the bridges are slow at school and office hours and all summer weekends.'),
 'LAK': ('Mandurah', 'M', 'Lakelands scores 4.3 of 5 from 7 residents on [Homely](https://www.homely.com.au/suburb-profile/lakelands-wa-6180) and Meadow Springs 4.4 from 2: quiet, good parks, neighbourly and safe. They miss places to eat and nightlife.', 'Little local traffic. Mandurah Road is busy at school and office hours, and the freeway to Perth queues north of Mortimer Road.'),
 'SH': ('Rockingham', 'R', 'Secret Harbour scores 4.3 of 5 from 23 residents on [Homely](https://www.homely.com.au/suburb-profile/secret-harbour-wa-6173): surf beach, shops and safety. Complaints are hoon drivers, and a former teacher is critical of the local schools.', 'Fine locally. The Kwinana Freeway to Perth is one of the worst queues in the state at peak hours, and widening work is due to start in 2026/27.'),
 'PK': ('Rockingham', 'R', 'Port Kennedy scores 4.3 of 5 from 7 residents on [Homely](https://www.homely.com.au/suburb-profile/port-kennedy-wa-6172): beaches, quiet and safe, with few restaurants and no nightlife.', 'Fine locally. The Kwinana Freeway to Perth is one of the worst queues in the state at peak hours, and widening work is due to start in 2026/27.'),
 'WK': ('Rockingham', 'R', 'Warnbro scores 4.1 of 5 from 19 residents on [Homely](https://www.homely.com.au/suburb-profile/warnbro-wa-6169) and Waikiki 4.3 from 11: family friendly, with shops, schools, trains and quiet streets. Some report burglaries and one difficult pocket of Warnbro (Green Meadows).', 'Fine locally, with Warnbro station for the train. The Kwinana Freeway to Perth queues badly at peak hours, and widening work is due to start in 2026/27.'),
 'COO': ('Rockingham', 'R', 'Cooloongup scores 4.3 of 5 from 6 residents on [Homely](https://www.homely.com.au/suburb-profile/cooloongup-wa-6168): good value, big blocks, lake and hospital nearby. They say some streets are rough, so check the street first.', 'Little local traffic. The Kwinana Freeway to Perth queues badly at peak hours, and widening work is due to start in 2026/27.'),
 'CLA': ('Perth north coast', 'N', 'Clarkson scores 4.2 of 5 from 20 residents on [Homely](https://www.homely.com.au/suburb-profile/clarkson-wa-6030): train, shops, schools and the beach 5 minutes away. Some mention break-ins, bored teenagers and noisy neighbours. It depends on the street.', 'Marmion Avenue and the Mitchell Freeway to Perth are slow at peak hours. The train from Clarkson avoids it.'),
 'MER': ('Perth north coast', 'N', 'Merriwa scores 4.2 of 5 from 9 residents on [Homely](https://www.homely.com.au/suburb-profile/merriwa-wa-6030): quiet, friendly, affordable and near the beaches. A few speak harshly of its reputation.', 'Marmion Avenue is crowded at peak hours. The Mitchell Freeway or the train is better for Perth.'),
 'BUT': ('Perth north coast', 'N', 'Butler scores 3.8 of 5 from 43 residents on [Homely](https://www.homely.com.au/suburb-profile/butler-wa-6036): parks, new shops, schools and the train. Opinions on safety are split: many have no problems, others report burglaries and hoon drivers, mostly in the south and east.', 'Speeding on Marmion Avenue and a slow car trip to Perth at peak hours. The train runs from Butler.'),
 'YAN': ('Perth north coast', 'N', 'Yanchep scores 4.3 of 5 from 13 residents on [Homely](https://www.homely.com.au/suburb-profile/yanchep-wa-6035): the lagoon, peace and safety. They miss shops and find the city far away.', 'Quiet locally. Marmion Avenue south is slow at peak hours. The train from Yanchep helps for Perth.'),
 'TWO': ('Perth north coast', 'N', 'Two Rocks scores 3.9 of 5 from 4 residents on [Homely](https://www.homely.com.au/suburb-profile/two-rocks-wa-6037): marina, beach and safety. They mention fast building work and long drives to big shops.', 'Quiet locally. Everything to the south goes over one road, which slows down at peak hours.'),
 'GEN': ('Geraldton', 'G', 'Northern edge of Geraldton. The city scores 3.7 of 5 from 12 residents on [Homely](https://www.homely.com.au/suburb-profile/geraldton-wa-6530): beaches and community, but constant wind, few shops and childcare places, and crime in some inner suburbs. Perth is about 4.5 hours by car or under an hour by plane.', 'Hardly any traffic. North West Coastal Highway carries heavy trucks.'),
 'GES': ('Geraldton', 'G', 'Geraldton scores 3.7 of 5 from 12 residents on [Homely](https://www.homely.com.au/suburb-profile/geraldton-wa-6530): beaches and community, but constant wind, few shops and childcare places, and crime and drugs named in Rangeway and Spalding. Perth is about 4.5 hours by car or under an hour by plane.', 'Hardly any traffic: everything in town is within about 10 minutes. Trucks use the highway and the port road.'),
 'BRM': ('Broome', 'K', 'Cable Beach has 2 reviews on [Homely](https://www.homely.com.au/suburb-profile/cable-beach-wa-6726), 3.1 of 5: a superb beach and low stress, but high living costs, 3 to 5 humid months and anti-social behaviour in town. Perth is a flight away.', 'Almost no traffic. In the wet season roads out of town can close.')}
SEA = {
 'B': dict(dive='Lena wreck, 3 km off Back Beach: 18 m deep, by boat ([Visit Bunbury Geographe](https://visitbunburygeographe.com.au/business/lena-dive-wreck/)). Binningup Reef: 2 to 12 m',
   water='Not confirmed for Bunbury. Perth, to the north, has about 23°C in February and 17°C in August.', vis='No figure confirmed. Described as excellent in calm summer weather ([WA Holiday Guide](https://www.waholidayguide.com.au/blog/bunbury-s-marine-life-top-spots-for-snorkeling-and-diving)).',
   best='Summer, when the sea is calm and warm.', shops='Coastal Water Dive, Bunbury (Google 4.9 from 30 reviews); Geographe Dive, Bunbury (5.0 from 19); Bunbury Dive.', surf='Dalyellup Beach is a beach break for beginners; Back Beach suits all levels. Summer brings little swell ([Wannasurf](https://en.wannasurf.com/spot/Australia_Pacific/Australia/WA/Perth_South))'),
 'R': dict(dive='Palm Beach (Churchill Park dive trail) from shore for all levels, Point Peron from shore with caves, Saxon Ranger wreck at 18 m by boat ([City of Rockingham](https://rockingham.wa.gov.au/facilities-and-recreation/sports-and-hobbies/snorkelling-and-diving))',
   water='About 23°C in February and 17°C in August (Perth, [weather-and-climate.com](https://weather-and-climate.com/average-monthly-water-Temperature,Perth-au,Australia)).', vis='Up to about 15 m from October to April, about 10 m at Point Peron ([WA Holiday Guide](https://www.waholidayguide.com.au/blog/scuba-diving-in-rockingham-exploring-the-underwater-world)).',
   best='October to April.', shops='Scubanautics Diving Academy, Rockingham (Google 4.7 from 206 reviews).', surf='Secret Harbour is the nearest patrolled surf beach. Summer brings little swell ([Wannasurf](https://en.wannasurf.com/spot/Australia_Pacific/Australia/WA/Perth_South))'),
 'M': dict(dive='Bouvard Reef for beginners and intermediates, Five Fathom Bank about 5 km offshore for experienced divers, James Service wreck. All by boat ([WA Travel](https://watravel.com.au/mandurah/mandurah-diving/))',
   water='About 23°C in February and 17°C in August (Perth, [weather-and-climate.com](https://weather-and-climate.com/average-monthly-water-Temperature,Perth-au,Australia)).', vis='Not confirmed for Mandurah. Rockingham, 30 to 40 km north, has up to about 15 m from October to April.',
   best='October to April, going by Rockingham.', shops='None found in Mandurah. Nearest: Scubanautics Diving Academy, Rockingham (Google 4.7 from 206 reviews).', surf='Avalon Point is a point break and Pyramids a sand bar, both for all levels. Summer brings little swell ([Wannasurf](https://en.wannasurf.com/spot/Australia_Pacific/Australia/WA/Perth_South))'),
 'N': dict(dive='Yanchep Lagoon is popular for snorkelling in calm, clear water, with a strong current at the outlet ([Tourism WA](https://www.westernaustralia.com/au/attraction/yanchep-lagoon/5e6b40c87a82947726760112)). Boats leave from Mindarie Marina',
   water='About 23°C in February and 17°C in August (Perth, [weather-and-climate.com](https://weather-and-climate.com/average-monthly-water-Temperature,Perth-au,Australia)).', vis='Not confirmed for this stretch.', best='Not confirmed. South of Perth it is October to April.',
   shops='Western Blue Dive & Charters, Mindarie (Google 5.0 from 32 reviews); Perth Diving Academy, Hillarys (4.4 from 208).', surf='The Spot at Two Rocks and Alkimos are the local breaks. Levels not confirmed'),
 'G': dict(dive='Point Moore and Champion Bay for beginners, Drummond Cove for all levels, South Tomi wreck and the Abrolhos Islands (60 km out) by boat ([WA Holiday Guide](https://www.waholidayguide.com.au/blog/geraldton-s-best-snorkeling-and-diving-spots))',
   water='About 24°C in February, 19°C in August and September, 22 to 23°C in December ([seatemperature.info](https://seatemperature.info/geraldton-water-temperature.html)).', vis='Not confirmed.', best='Any calm day. The Abrolhos can be dived all year ([Coral Coast](https://www.australiascoralcoast.com/page/diving-coral-coast)). Summer wind often spoils afternoons.',
   shops='Batavia Coast Dive & Watersports, Geraldton (Google 4.8 from 24 reviews).', surf='Back Beach is the main break, Sunset Beach works on bigger spring and autumn swells. Best June to August; summer is very windy ([Surf Atlas](https://thesurfatlas.com/australia-surfing/geraldton-surf/))'),
 'K': dict(dive='Little diving close to town: flying-boat wrecks in Roebuck Bay show only at very low tide ([Wikivoyage](https://en.wikivoyage.org/wiki/Broome))', water='Not confirmed. Tropical: warm all year.', vis='Not confirmed. Big tides stir up the bay.', best='May to October, the dry season.',
   shops='Diverse Watersports & Marine, Broome (Google 4.7 from 26 reviews).', surf='No real surf: small, gentle waves from May to October')}
SHOP = dict(x.split('=') for x in ('Farmer Jacks Port Kennedy=4.2 from 407;PK Fresh Village Grocer=3.9 from 477;Woolworths Warnbro=4.1 from 789;Coles Warnbro=4.1 from 482;Woolworths Waikiki=4.2 from 845;Cooloongup IGA=4.1 from 763;Coles Secret Harbour=4.2 from 308;Woolworths Secret Harbour=4.2 from 587;Woolworths Geraldton=4.1 from 599;Rigters IGA Durlacher=4.5 from 719;Coles Geraldton=4.0 from 731;Woolworths Seacrest=4.3 from 519;Glenfield IGA=4.1 from 386;Midwest Fresh Market=4.8 from 28;IGA Mandurah=3.7 from 586;Coles Mandurah Forum=4.1 from 739;Woolworths Miami Plaza=4.1 from 484;Coles Meadow Springs=4.2 from 357;Coles Florida=4.3 from 187;Woolworths Mandurah Forum=4.2 from 1,175;Coles Halls Head=4.0 from 311;Aldi Halls Head=4.2 from 619;Coles Lakelands=4.1 from 431;Aldi Lakelands=4.2 from 448;Coles Erskine=4.1 from 289;IGA Dawesville=3.9 from 197;Aldi Mandurah=4.3 from 997;Woolworths Bunbury Plaza=4.2 from 641;Coles South Bunbury=3.9 from 556;South Bunbury Marketplace=4.0 from 422;Spudshed Australind=4.3 from 1,392;Coles Australind=4.0 from 377;Woolworths Treendale=4.0 from 394;Woolworths Dalyellup=4.0 from 452;Aldi Dalyellup=5.0 from 9;IGA Quinns Rocks=4.1 from 561;IGA Merriwa=4.0 from 321;Coles Ocean Keys=4.0 from 690;Woolworths Clarkson=4.0 from 512;Farmer Jacks Butler=4.1 from 616;Spudshed Butler=4.2 from 1,001;IGA Two Rocks=4.5 from 358;Woolworths Two Rocks=4.1 from 14;Coles Trinity Village=4.1 from 379;Woolworths Yanchep=3.9 from 555;Coles Yanchep=4.0 from 105;Woolworths Broome=4.1 from 916;IGA Xpress Broome=3.8 from 108').split(';'))
HOSP = {'Rockingham General Hospital': '3.1 from 525', 'Peel Health Campus': '3.0 from 441', 'Geraldton Regional Hospital': '3.9 from 80', 'Bunbury Hospital': '3.2 from 54, emergency department', 'Joondalup Health Campus': '2.9 from 755'}
RENT = {'B': 'Bunbury houses let for a median of about A$645 a week in mid 2026', 'G': 'Geraldton houses let for a median of about A$580 a week in June 2026, and 3 Turnstone Way (4 bedrooms, pool) is let at A$725', 'K': 'Broome is the dearest rental town in the state: a median of about A$1,100 a week in June 2026',
        'R': 'Perth houses let for a median of A$750 a week in September 2026; 6 Raven Lane in Warnbro (5 bedrooms, pool) is let at A$700', 'M': 'Perth houses let for a median of A$750 a week in September 2026; Mandurah was not confirmed', 'N': 'Perth houses let for a median of A$750 a week in September 2026'}
RSRC = {'B': '[Geraldton Guardian](https://www.geraldtonguardian.com.au/news/geraldton-guardian/geraldton-rental-prices-up-almost-10-per-cent-over-the-year-still-seen-as-affordable-to-live-in-regional-wa-c-22560419)'}
RSRC['G'] = RSRC['K'] = RSRC['B']
for k in 'RMN': RSRC[k] = '[REIWA](https://reiwa.com.au/news/perth-property-price-growth-slowed-significantly-in-the-september-2026-quarter)'
HAZ = '''1 -33.396645,115.626101 0 0 0 10 10 1962;2 -32.358835,115.747806 1 0 0 6 8 747;3 -32.4009,115.769183 0 0 1 6 6 2423;4 -28.673192,114.620086 0 1 1 16 22 817;5 -32.353586,115.749765 0 0 0 4 8 733;6 -28.818483,114.633804 0 0 0 52 54 976;7 -32.348009,115.755824 0 0 0 6 8 1181;8 -28.81112,114.633177 0 0 0 46 46 1136;9 -31.539121,115.631983 0 0 0 18 26 1239;10 -32.534694,115.694906 0 0 0 12 16 372;11 -28.817388,114.636319 0 0 0 50 52 1247;12 -31.631384,115.706461 0 0 0 44 46 2827;13 -32.341097,115.747675 0 0 0 6 10 352;14 -32.348274,115.749838 0 0 0 6 8 628;15 -32.332226,115.759992 0 0 0 4 8 1542;16 -32.338484,115.765811 0 0 1 8 10 2059;17 -32.624922,115.636167 0 0 1 20 26 528;18282205 -28.716726,114.645246 0 0 0 40 40 2562;18251049 -28.718067,114.642515 0 0 0 34 36 2278;18297554 -28.772122,114.616773 0 0 0 22 26 643;18224021 -28.786502,114.61951 0 0 1 20 24 1237;18347239 -28.792829,114.616524 0 0 1 6 6 536;18334573 -28.818688,114.626905 0 0 1 6 10 331;17691375 -28.823144,114.636798 0 0 0 58 64 1067;18233379 -28.824661,114.63242 1 0 1 14 20 608;18158895 -28.676202,114.612354 1 1 0 8 14 164;18167617 -31.503834,115.604873 0 0 0 22 26 1238;18344233 -31.510024,115.603999 0 0 0 16 22 723;18052690 -31.539986,115.625675 1 0 0 12 24 711;18267135 -31.662242,115.715787 0 0 0 14 20 2489;18292790 -31.668453,115.715274 0 0 0 20 24 2210;17872499 -31.674954,115.727417 0 0 0 30 36 2736;18077191 -31.681341,115.732873 0 0 1 28 36 2892;18269077 -31.686693,115.734172 0 0 1 26 28 2893;18278893 -32.28828,115.77 1 0 0 4 6 3647;18294361 -32.316223,115.763991 0 0 1 6 6 2286;18169569 -32.31757,115.757018 0 0 0 4 6 1619;18184885 -32.335774,115.761478 0 0 0 6 8 1651;17879397 -32.346791,115.767232 0 0 1 6 10 2228;18338578 -32.363436,115.754787 0 0 0 6 8 1556;17804326 -32.399887,115.763744 0 0 0 2 14 1968;18012964 -32.481077,115.76101 0 0 0 4 6 1476;18204632 -32.483862,115.757893 0 0 1 6 10 1244;18261848 -32.52081,115.734735 0 0 0 4 4 795;18253517 -32.544345,115.732996 0 0 0 4 4 436;18133776 -32.545769,115.729526 0 1 0 4 4 83;18244101 -32.550657,115.747972 0 0 0 6 6 863;18227528 -32.567827,115.671403 0 0 0 2 6 412;18174586 -32.627507,115.636054 0 0 1 22 30 521;18035026 -32.633361,115.634182 1 0 1 12 20 871;18321270 -33.147371,115.692002 1 0 0 10 24 541;18310924 -33.260148,115.726853 0 0 0 10 14 1049;18085767 -33.278948,115.719844 0 0 0 20 34 635;18281971 -33.287893,115.721083 1 1 0 18 28 842;18131292 -33.349621,115.632667 0 0 0 6 8 1121;18249984 -33.37224,115.621315 1 0 0 28 36 736;18315405 -33.372494,115.64948 1 0 1 10 24 3267;18164969 -33.376223,115.655599 0 0 0 24 26 3927;17887969 -33.405273,115.614843 0 0 0 22 28 1235;17919613 -17.956464,122.212436 0 0 0 - - 990'''
ESTUARY = {'18253517', '18133776', '18244101', '18310924', '18085767', '18281971'}
EROSION = {'4': 'Drummond Cove', '18158895': 'Drummond Cove', '18227528': 'Falcon Bay', '18261848': 'the northern beaches of Mandurah', '18321270': 'the Binningup seawall', '18344233': 'Two Rocks', '18167617': 'Two Rocks'}
BEACHWALK_KM = 1.0
haz = {}
for r in HAZ.split(';'):
    i, ll, b, f, n, lo, hi, m = r.split(' '); la, lo2 = map(float, ll.split(','))
    haz[i] = dict(at=[la, lo2], bush=b == '1', flood=f == '1', noise=n == '1', elev=None if lo == '-' else [int(lo), int(hi)], tide_m=int(m), tide='estuary' if i in ESTUARY else 'sea', erosion=EROSION.get(i))

legs = lambda s: [(a.rsplit(':', 2)[0], float(a.rsplit(':', 2)[1]), int(a.rsplit(':', 2)[2])) for a in re.split(r',(?=\S)', s) if a]
routes = {l.split('|')[0]: [legs(x) for x in l.split('|')[1:]] for l in rd('routes.txt')}
sl = rd('schools.txt'); SC = {a.split('=')[0]: a.split('=')[1:] for a in sl[0].split(';')}
schools = {}
for l in sl[1:]:
    i, s = l.split('|'); schools[i] = [(SC[a.split(':')[0]], *a.split(':')[1:]) for a in s.split(',')]


def school(i):
    out = []
    for (name, sc), km, mn, role in schools[i]:
        tag = ' and '.join({'n': 'nearest', 'e': 'best score for the early years within about 13 minutes', 's': 'best score for later years within about 18 minutes'}[c] for c in role)
        out.append(f'{name}: {km} km, {mn} min by car; score {sc or "not published"}{" of 100" if sc else ""} ({tag})')
    t = '. '.join(out) + '. Scores: [SchoolRank](https://schoolrank.com.au) 2026, unofficial, 50 is the national average. Google shows no star rating for schools.'
    if i == '18321270': t = t.replace(' (nearest and best score for the early years within about 13 minutes)', ' (nearest)') + ' No school within 15 minutes.'
    return t


def beach(i, cat):
    b = routes[i][4]
    if not b: return f'Ocean beach: {routes[i][2][0][0]}, {routes[i][2][0][1]} km, {routes[i][2][0][2]} min by car. The water nearby is the estuary.'
    n, km, mn = b[0]; est = 'estuary' in n
    t = f'{n}: {km} km, about {mn} min on foot.'
    if est: t += f' This is an estuary beach. Ocean beach: Blue Bay in Halls Head, {routes[i][3][0][1]} km, {routes[i][3][0][2]} min by car.'
    return t


def spots(L): return ', '.join(f'{n} {km} km, {mn} min' for n, km, mn in L) + ' by car'


node = json.loads(subprocess.check_output(['node', '-e', "const {H}=require('./data.js');console.log(JSON.stringify(H))"], cwd=H))
old = {str(h['n']): h for h in node}; on = {l.split('|')[0]: l.split('|') for l in rd('old_notes.txt')}
rec, notes = [], []


def add(id, key, ar, title, p, pt, bd, ba, m, mn, land, yr, pool, extras, cat, sea, agent, listed, council, water, photo, why, trade, notfor, risk, checks, links, found, market='', photo_note=''):
    reg, sk, living, traffic = AREA[ar]; S = SEA[sk]; R = routes[key]; hz = haz[key]
    p = int(p) if p else None; total = allin(p) if p else None
    b = [f'{bd} bedrooms' + (f' ({mn})' if mn and not m else ''), f'{ba} bathroom' + ('s' if int(ba) > 1 else ''), (f'{m} m² floor area' + (f' ({mn})' if mn else '')) if m else 'floor area not confirmed', f'on a {land} m² plot', f'built {yr}' if yr else 'build year not confirmed']
    f = {'Price / all-in': price_text(p, pt), 'Building': ', '.join(b) + '.' + (f' {extras}.' if extras else ''), 'Pool': pool + '. Condition and barrier certificate not confirmed.',
         'Beach': beach(key, cat), 'Sea view': sea, 'Living there': living, 'School': school(key),
         'Hospital': f'{R[1][0][0]}: {R[1][0][1]} km, about {R[1][0][2]} min by car; Google ' + (HOSP[R[1][0][0]] + ' reviews.' if R[1][0][0] in HOSP else 'rating not confirmed.').replace('department reviews', 'department'),
         'Shops': '. '.join(f'{n}: {km} km, {mn2} min by car; Google {SHOP[n]} reviews' for n, km, mn2 in R[0]) + '.',
         'Surf': spots(R[2]) + '. ' + S['surf'] + '.', 'Dive': spots(R[3]) + '. ' + S['dive'] + '.', 'Water': S['water'], 'Visibility': S['vis'], 'Best dive months': S['best'], 'Dive shops': S['shops'],
         'Rental': f'Not confirmed for this house. {RENT[sk]} ({RSRC[sk]}). Short stays need the state register, and outside Perth the council decides.',
         'Risk': (risk + ' ' if risk else '') + 'Nobody has viewed the house or checked the title, approvals or pool fence.', 'Agent': agent}
    f = {k: dollars(v) for k, v in f.items()}
    rec.append(dict(id=id, title=title, region=reg, area=None, area_notes='', fields=f, links=links, category=cat or None, price_aud=p, price_text=pt, allin_aud=total, council_aud=int(council) if council else None, water_aud=int(water) if water else None,
                    lat=hz['at'][0], lng=hz['at'][1], status='for sale (advert checked 28 Dec 2026)', found=found, added=found, checked=DAY, listed=listed or None, over_budget=bool(total and total > BUDGET), status_code='live', photo=photo, photo_note=photo_note))
    notes.append('|'.join([id, why, trade, notfor, traffic, 'need' if ar not in ('BUN',) else 'ok', checks, market])); HAZOUT[id] = hz


HAZOUT = {}
UPD = {'10': dict(p=900000, pt='Offers above A$900,000', council='', water=''), '1': dict(council=3046, water=1099), '4': dict(council=3800, water=1643), '6': dict(council=3800, water=1643), '15': dict(council=2284, water=1191), '16': dict(council=2576, water=1228), '3': dict(yr=2005), '17': dict(pt='Mid A$900,000s (A$950,000 used here)')}
WALK = {i for i, r in routes.items() if r[4] and r[4][0][1] <= BEACHWALK_KM and 'estuary' not in r[4][0][0]}
HOLD = {'2', '4', '6', '9', '13', '15', '16'}
for i, h in old.items():
    n = on[i]; u = UPD.get(i, {})
    sea = 'Not confirmed. The advert does not claim one, and we have not been able to check all its photos.' if i in HOLD else 'None seen in the advert photos.'
    if i == '17': sea = 'Not confirmed. The advert speaks of a coastal outlook with sunset views, but its photos show only sky and roofs.'
    ex = h.get('x', ''); pool = 'Private pool. The advert says: ' + h['pool']
    links = [dict(label='Original listing (REIWA)', url='https://reiwa.com.au/' + h['u'])] + ([dict(label=h['u2'][0], url=h['u2'][1])] if h.get('u2') else [])
    risk = h['k'] + (' Inside a road-noise zone.' if haz[i]['noise'] else '')
    risk = risk.replace('Over €600,000 at the figure used. The hospital is 23 minutes away.', 'Over the budget at the figure used.').replace('only about A$50,000 of room', 'only about A$50,000 of room')
    add(i, i, n[1], n[2], u.get('p', h['p']), u.get('pt', h['pt']), str(h['bd']) if not h.get('bn') else str(h['bd']), h['ba'], h.get('m'), h.get('mn') or h.get('bn'), h['pl'], u.get('yr', h.get('yr')), pool, ex, 'beachwalk' if i in WALK else '', sea, h['ag'], '', u.get('council', ''), u.get('water', ''), h['ph'], n[3], n[4], n[5], risk, n[6], links, '2026-12-26', '', h.get('pn', ''))
SUB = {'Tarcoola Beach': 'tarcoola-beach-6530'}
PC = dict(Waggrakine=6530, Geraldton=6530, Wandina=6530, Yanchep=6035, Merriwa=6030, Clarkson=6030, Cooloongup=6168, Waikiki=6169, Warnbro=6169, Lakelands=6180, Mandurah=6210, Falcon=6210, Dawesville=6211, Binningup=6233, Australind=6233, Withers=6230, Dalyellup=6230)
PC.update({'Mahomets Flats': 6530, 'Tarcoola Beach': 6530, 'Drummond Cove': 6532, 'Two Rocks': 6037, 'Port Kennedy': 6172, 'Secret Harbour': 6173, 'Meadow Springs': 6210, 'Dudley Park': 6210, 'South Bunbury': 6230, 'College Grove': 6230, 'Cable Beach': 6726})
BEDS = {'18297554': 5, '18292790': 5, '17879397': 5, '18249984': 5, '18164969': 5}
for l in sorted(rd('new_houses.txt'), key=lambda l: int(l.split('|')[1])):
    v, n, ar, title, p, pt, bd, ba, m, mn, land, yr, pool, ex, cat, sea, ag, listed, council, water, ph, why, trade, notfor, risk, ck = l.split('|')
    st, sub = title.replace(' (Broome)', '').split(', '); ss = f"{sub.lower().replace(' ', '-')}-{PC[sub]}"
    url = f"https://view.com.au/property/wa/{ss}/{st.lower().replace(' ', '-')}-{v}/"
    photo = f"https://view.com.au/viewstatic/images/listing/{BEDS.get(v, 4)}-bedroom-house-in-{ss.rsplit('-', 1)[0]}-wa-{PC[sub]}/600-min/{v}-{ph}"
    if (cat == 'beachwalk') != (v in WALK) and cat in ('', 'beachwalk'): print('check beachwalk', v, title)
    if haz[v]['noise'] and 'noise' not in risk: risk += ' Inside a road-noise zone.'
    y, mo, dd = listed.split('-'); months = 'January February March April May June July August September October November December'.split()
    add(n, v, ar, title, p, pt, bd, ba, m, mn, land, yr, pool, ex, cat, sea, ag, listed, council, water, photo, why, trade, notfor, risk, ck, [dict(label='Original listing (view.com.au)', url=url)], DAY, f'On the market since {int(dd)} {months[int(mo)-1]} {y}.')
json.dump(dict(updated=DAY, fx_usd_per_aud=FX, budget_aud_allin=BUDGET, listings=rec), open(os.path.join(H, '..', 'listings.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(HAZOUT, open(os.path.join(D, 'hazard.json'), 'w'), indent=0)
open(os.path.join(H, 'notes.txt'), 'w', encoding='utf-8').write('# id|why this price|trade-off|not for you if ...|traffic|car (need, ok, no)|checks key=C|P|A:note;...|market note\n' + '\n'.join(notes) + '\n')
print(len(rec), 'houses')

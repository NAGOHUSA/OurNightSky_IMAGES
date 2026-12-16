#!/usr/bin/env python3
"""Builds sats/places.js: simple outlines of countries and seas, so the satellite scene can say what a satellite is flying over.
Source: Natural Earth 1:110m (public domain). Only needed again if the names should change.
usage: python3 sats/make_places.py"""
import json, pathlib, urllib.request
B = 'https://cdn.jsdelivr.net/gh/nvkelso/natural-earth-vector@5.1.2/geojson/'
get = lambda f: json.load(urllib.request.urlopen(B + f, timeout=60))['features']
NAME = {'United States of America': 'the United States', 'Somaliland': 'Somalia', 'N. Cyprus': 'Cyprus', 'W. Sahara': 'Western Sahara', 'Dem. Rep. Congo': 'the Democratic Republic of the Congo',
        'Georgia': 'the country of Georgia', 'Congo': 'the Republic of the Congo', 'Central African Rep.': 'the Central African Republic', 'S. Sudan': 'South Sudan', 'Dominican Rep.': 'the Dominican Republic', 'Bosnia and Herz.': 'Bosnia and Herzegovina',
        'Eq. Guinea': 'Equatorial Guinea', 'eSwatini': 'Eswatini', 'Falkland Is.': 'the Falkland Islands', 'Solomon Is.': 'the Solomon Islands', 'Fr. S. Antarctic Lands': 'the Kerguelen Islands',
        'United Kingdom': 'the United Kingdom', 'Netherlands': 'the Netherlands', 'Philippines': 'the Philippines', 'Bahamas': 'the Bahamas', 'Gambia': 'the Gambia', 'United Arab Emirates': 'the United Arab Emirates'}
SEA = {'SOUTHERN OCEAN': 'the Southern Ocean', 'INDIAN OCEAN': 'the Indian Ocean', 'Gulf of Mexico': 'the Gulf', 'Hudson Bay': 'Hudson Bay', 'Baffin Bay': 'Baffin Bay'}


def polys(g):
    P = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
    def thin(ring):      # 0.1 degree is plenty here; drop points that round to the same place
        r = [[round(x, 1), round(y, 1)] for x, y, *_ in ring]
        return [q for i, q in enumerate(r) if not i or q != r[i - 1]]
    return [[thin(ring) for ring in p] for p in P]


def area(P):
    return sum(abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p[0], p[0][1:]))) for p in P)


def pack(features, name):
    out = [[name(f['properties']), polys(f['geometry'])] for f in features]
    return sorted(out, key=lambda x: area(x[1]))      # small places first: Lesotho before South Africa, a sea before its ocean


land = pack(get('ne_110m_admin_0_countries.geojson'), lambda p: NAME.get(p['NAME'], p['NAME']))
sea = pack(get('ne_110m_geography_marine_polys.geojson'), lambda p: SEA.get(p['name'], 'the ' + p['name']))
o = pathlib.Path(__file__).with_name('places.js')
o.write_text('// Natural Earth 1:110m, public domain. Made by sats/make_places.py\nwindow.ONS_PLACES=' + json.dumps({'land': land, 'sea': sea}, separators=(',', ':'), ensure_ascii=False) + ';\n')
print(o, o.stat().st_size, sorted(x[0] for x in land), [x[0] for x in sea])

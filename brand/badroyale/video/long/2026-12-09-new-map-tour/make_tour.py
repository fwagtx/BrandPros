"""Generate "Every place on the new Fortnite map" (v44.00 map tour) from brand/badroyale/sources/: what changed on Dec 6
(daily snapshots), every named location, landmark, Infinite Ruins and Infinity Vault, drop guide. Directions and
distances as in make_lastlook.py (100 map units = 1 meter, rounded to 10 m, said as "about").

    python3 make_tour.py
"""
import json
import math
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(BR, "sources")
sys.path.insert(0, os.path.join(BR, "auto"))
import new_where as W  # noqa: E402

pois = json.load(open(os.path.join(SRC, "map.json")))["data"]["pois"]
news = json.load(open(os.path.join(SRC, "news.json")))["data"]["br"]["motds"]
named = [p for p in pois if ".POI." in p["id"]]
marks = [p for p in pois if ".POI." not in p["id"]]
a = [W.px(p) for p in named]
W.C[0], W.C[1] = sum(x for x, y in a) / len(a), sum(y for x, y in a) / len(a)
SAY = {"44.00": "44 point oh oh", "43.11": "43 point 11"}


def m(p, q):
    return math.hypot(p["location"]["x"] - q["location"]["x"], p["location"]["y"] - q["location"]["y"]) / 100


def r10(v):
    return int(round(v / 10.0) * 10)


def ang(p):
    x, y = W.px(p)
    return math.degrees(math.atan2(x - W.C[0], W.C[1] - y)) % 360


def compass(p, q):
    (x0, y0), (x1, y1) = W.px(p), W.px(q)
    a_ = math.degrees(math.atan2(x1 - x0, y0 - y1)) % 360
    return ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"][int((a_ + 22.5) // 45) % 8]


def where(p):
    return W.direction(*W.px(p))


def say(t):
    for k, v in SAY.items():
        t = t.replace(k, v)
    return t


phrases, segs, claims = [], [], []


def ph(text, pause=0.25):
    d = {"text": text, "pause": pause}
    if say(text) != text:
        d["say"] = say(text)
    phrases.append(d)
    return len(phrases) - 1


def pin(p, z, kind, label=""):
    x, y = W.px(p)
    return {"type": "map", "p": len(phrases), "x": x, "y": y, "z": z, "name": p["name"],
            "sub": f"{kind} · {where(p).replace(' of the island', ' of the map').replace('the island', 'the map')}", "pins": [{"x": x, "y": y, "label": label}]}



build = json.load(open(os.path.join(SRC, "build.json")))["data"]["build"]
ver = build.split("Release-")[1].split("-")[0]
import glob
from collections import Counter
snaps, builds = {}, {}
for f in sorted(glob.glob(os.path.join(SRC, "history", "*-map.json"))):
    snaps[os.path.basename(f)[:10]] = sorted(p["name"] for p in json.load(open(f))["data"]["pois"])
for f in sorted(glob.glob(os.path.join(SRC, "history", "*-build.json"))):
    builds[os.path.basename(f)[:10]] = json.load(open(f))["data"]["build"].split("Release-")[1].split("-")[0]
changes, prev_d = [], None
for d in sorted(snaps):
    if prev_d and snaps[d] != snaps[prev_d]:
        changes.append({"date": d, "build": builds.get(d), "added": sorted(set(snaps[d]) - set(snaps[prev_d])),
                        "removed": sorted(set(snaps[prev_d]) - set(snaps[d])), "count_before": len(snaps[prev_d]), "count_after": len(snaps[d])})
    prev_d = d
hist = {"note": "Daily snapshots of Epic's official map places (sources/history/*-map.json) and game build (*-build.json); "
                "changes = days the list of places differed from the day before (names compared as sets).",
        "first_day": min(snaps), "last_day": max(snaps), "changes": changes, "builds_by_day": builds, "places_today": snaps[max(snaps)]}
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
json.dump(hist, open(os.path.join(HERE, "sources", "map-history.json"), "w"), indent=1, ensure_ascii=False)
last = changes[-1]
assert last["date"] == "2026-12-06" and last["build"] == ver == "44.00" and last["count_before"] == 16 and last["count_after"] == len(pois) == 42, last
old_ver = builds[max(d for d in builds if d < last["date"])]
assert old_ver == "43.11"
cnt = Counter(p["name"] for p in marks)
multi = {n: [p for p in marks if p["name"] == n] for n, c in cnt.items() if c > 1}
single = [p for p in marks if cnt[p["name"]] == 1]
assert sorted(multi) == ["Infinite Ruins", "Infinity Vault"] and len(multi["Infinite Ruins"]) == 8 and len(multi["Infinity Vault"]) == 6
assert len(named) == 14 and len(single) == 14
nnames = len(set(p["name"] for p in pois))

def day(d):
    n = int(d[-2:])
    return f"{ {'11': 'November', '12': 'December', '10': 'October'}[d[5:7]]} {n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def quote(title, lines, intro, kicker="IN-GAME NEWS"):
    body = next(t for t in news if t["title"] == title)["body"]
    for ln in lines:
        assert ln in body, (title, ln)
    p0 = len(phrases)
    segs.append({"type": "quote", "p": p0, "kicker": kicker, "title": title,
                 "lines": [{"p": p0 + 1 + i, "text": ln} for i, ln in enumerate(lines)]})
    ph(intro, 0.2)
    for ln in lines:
        ph(ln, 0.2)
    claims.append({"text": f"{title} news tile", "source": "news.json", "match": [title] + lines})



# ---- intro
segs.append({"type": "title", "p": 0, "kicker": f"v{ver} MAP TOUR", "lines": ["Every place on the", "new Fortnite map"]})
ph(f"There's a brand new Fortnite map, and this is every place on it: {len(named)} named locations, {len(single)} landmarks, {len(multi['Infinite Ruins'])} Infinite Ruins and {len(multi['Infinity Vault'])} Infinity Vaults.")
segs.append({"type": "stat", "p": 1, "big": str(len(pois)), "label": "spots on the official map"})
ph(f"That's {len(pois)} spots on the official map, with {nnames} different names.")
ph("Everything here comes straight from Epic's official map data and in-game news. Let's go!", 0.4)
claims += [{"text": f"{len(pois)} places: {len(named)} named, {len(single)} single landmarks, 8 Infinite Ruins, 6 Infinity Vaults; {nnames} names", "source": "map.json",
            "match": [p["name"] for p in pois], "visual": f"{len(named)} ids with .POI., {len(marks)} UnNamedPOI ids"},
           {"text": f"Game build is v{ver}", "source": "build.json", "match": [f"Release-{ver}"]}]

# ---- what changed
segs.append({"type": "stat", "p": len(phrases), "chapter": "What changed", "big": f"v{ver}", "label": f"new map since {day(last['date']).replace('December', 'Dec')}"})
ph(f"First, what changed. Our daily snapshots of the official map show it: on {day(last['date'])}, the game went from version {old_ver} to version {ver}.", 0.2)
ph(f"All {last['count_before']} old places were gone, and {last['count_after']} new spots took their place.", 0.3)
claims.append({"text": f"{last['date']}: {old_ver} -> {ver}, {last['count_before']} places before, {last['count_after']} after, none kept",
               "source": "map-history.json", "match": [f'"date": "{last["date"]}"', f'"build": "{ver}"', f'"count_before": {last["count_before"]}', f'"count_after": {last["count_after"]}'] + last["removed"]})
assert not set(last["removed"]) & set(snaps[last["date"]])
quote("A New Era Begins Now", ["Explore an uncharted Continent, win a match to become an Infinite and carry the winning loadout into an active match!"],
      "And here's how Epic's in-game news puts it.")
ph("Uncharted, so let's chart it.", 0.4)

NEWS_LINE = {}

# ---- part 1: named locations, clockwise from the north
tour = sorted(named, key=ang)
segs.append({"type": "title", "p": len(phrases), "chapter": f"{len(named)} named locations", "kicker": "PART 1", "lines": [f"The {len(named)} named", "locations"]})
ph(f"Part one: the {len(named)} named locations, clockwise from the north.", 0.3)
opener = ["First up, {n}, {w}.", "Next, {n}, {w}.", "{n} is {w}.", "Then {n}, {w}.", "After that, {n}, {w}.", "Keep going and you hit {n}, {w}."]
for i, p in enumerate(tour):
    segs.append(pin(p, 1.35, "Named location"))
    ph(opener[0 if i == 0 else 1 + (i - 1) % 5].format(n=p["name"], w=where(p)), 0.2)
    nn = sorted([q for q in named if q is not p], key=lambda q: m(p, q))
    ph(f"Its closest neighbors are {nn[0]['name']} and {nn[1]['name']}.", 0.25)
    claims.append({"text": f"{p['name']}: named location, {where(p)}, closest {nn[0]['name']}, then {nn[1]['name']}",
                   "source": "map.json", "match": [p["name"], nn[0]["name"], nn[1]["name"]],
                   "visual": f"map pixel {W.px(p)}; distances between official POI coordinates"})
    lm = [k for k in single if min(named, key=lambda q: m(k, q)) is p]
    for k in lm:
        ph(f"Landmark nearby: {k['name']}, about {r10(m(p, k))} meters away.", 0.25)
        claims.append({"text": f"{k['name']} ~{r10(m(p, k))} m from {p['name']}", "source": "map.json", "match": [k["name"], p["name"]], "visual": "distance between official POI coordinates"})
    if i < len(tour) - 1:
        q = tour[i + 1]
        ph(f"Next stop: {q['name']}, about {r10(m(p, q))} meters to the {compass(p, q)}.", 0.3)
        claims.append({"text": f"{p['name']} to {q['name']}: ~{r10(m(p, q))} m {compass(p, q)}", "source": "map.json", "match": [p["name"], q["name"]],
                       "visual": "distance and compass bearing between official POI coordinates"})

segs.append({"type": "code", "p": len(phrases)})
ph("Quick one: if you're grabbing anything from the Item Shop, use code BAD. It really helps the channel.", 0.4)

# ---- part 2: single landmarks
segs.append({"type": "title", "p": len(phrases), "chapter": f"{len(single)} landmarks", "kicker": "PART 2", "lines": [f"The {len(single)} landmarks"]})
ph(f"Part two: the {len(single)} landmarks.", 0.3)
for i, p in enumerate(sorted(single, key=ang)):
    segs.append(pin(p, 1.5, "Landmark"))
    ph(opener[0 if i == 0 else i % 5 + 1].format(n=p["name"], w=where(p)), 0.2)
    nn = sorted(named, key=lambda q: m(p, q))
    d0 = r10(m(p, nn[0]))
    ph(f"It's about {d0} meters from {nn[0]['name']}, the closest named location." if d0 > 50 else f"It sits right at {nn[0]['name']}, only about {d0} meters away.", 0.25)
    claims.append({"text": f"{p['name']}: landmark, {where(p)}, closest named {nn[0]['name']} ~{d0} m", "source": "map.json", "match": [p["name"], nn[0]["name"]],
                   "visual": f"map pixel {W.px(p)}; distances between official POI coordinates"})

# ---- part 3: the Infinite spots
segs.append({"type": "title", "p": len(phrases), "chapter": "Infinite Ruins and Vaults", "kicker": "PART 3", "lines": ["Infinite Ruins", "& Infinity Vaults"]})
ph("Part three: two names that show up again and again across the island.", 0.3)
for n_ in ("Infinite Ruins", "Infinity Vault"):
    g = multi[n_]
    xs, ys = [W.px(p)[0] for p in g], [W.px(p)[1] for p in g]
    segs.append({"type": "map", "p": len(phrases), "x": round(sum(xs) / len(xs), 1), "y": round(sum(ys) / len(ys), 1), "z": 0.55,
                 "name": f"{len(g)}× {n_}", "sub": "Landmarks · all over the map", "pins": [{"x": x, "y": y, "label": ""} for x, y in zip(xs, ys)]})
    near = Counter(min(named, key=lambda q: m(p, q))["name"] for p in g)
    top = sorted(near, key=lambda k: (-near[k], k))
    plural = "Infinite Ruins" if n_ == "Infinite Ruins" else "Infinity Vaults"
    ph(f"There are {len(g)} {plural} on the map, all pinned here.", 0.2)
    closest = min(g, key=lambda p: math.hypot(W.px(p)[0] - W.C[0], W.px(p)[1] - W.C[1]))
    cn = min(named, key=lambda q: m(closest, q))
    ph(f"The one closest to the middle of the island is about {r10(m(closest, cn))} meters from {cn['name']}.", 0.3)
    claims.append({"text": f"{len(g)} {n_} landmarks; closest to middle ~{r10(m(closest, cn))} m from {cn['name']}", "source": "map.json",
                   "match": [n_, cn["name"]], "visual": "count of POIs with that name; centroid of named locations as the middle"})

# ---- part 4: drop guide
pairs = [(m(p, q), p, q) for i, p in enumerate(named) for q in named[i + 1:]]
close, far = min(pairs, key=lambda t: t[0]), max(pairs, key=lambda t: t[0])
lone = max(named, key=lambda p: min(m(p, q) for q in named if q is not p))
lone_d = min(m(lone, q) for q in named if q is not lone)
mid = min(named, key=lambda p: math.hypot(W.px(p)[0] - W.C[0], W.px(p)[1] - W.C[1]))


def pair_seg(p, q, title, sub):
    (x0, y0), (x1, y1) = W.px(p), W.px(q)
    return {"type": "map", "p": len(phrases), "x": round((x0 + x1) / 2, 1), "y": round((y0 + y1) / 2, 1), "z": 1.1 if m(p, q) < 500 else 0.62,
            "name": title, "sub": sub, "pins": [{"x": x0, "y": y0, "label": ""}, {"x": x1, "y": y1, "label": ""}]}


segs.append({"type": "title", "p": len(phrases), "chapter": "Drop guide", "kicker": "PART 4", "lines": ["Drop guide"]})
ph("Part four: a quick drop guide, from the same map data.", 0.3)
segs.append(pair_seg(close[1], close[2], "Closest pair", f"{close[1]['name']} + {close[2]['name']}"))
ph(f"The two named locations closest together are {close[1]['name']} and {close[2]['name']}, about {r10(close[0])} meters apart.", 0.2)
ph("Land at one, and you can rotate into the other fast.", 0.3)
segs.append(pin(lone, 1.3, "Most isolated"))
ph(f"The most isolated named location is {lone['name']}. Its closest neighbor is about {r10(lone_d)} meters away.", 0.2)
ph("More room to loot before anyone shows up.", 0.3)
segs.append(pair_seg(far[1], far[2], "Farthest apart", f"{far[1]['name']} ↔ {far[2]['name']}"))
ph(f"The two named locations farthest apart are {far[1]['name']} and {far[2]['name']}, about {r10(far[0])} meters across the island.", 0.3)
segs.append(pin(mid, 1.3, "Closest to the middle"))
ph(f"And the named location closest to the middle of the island is {mid['name']}.", 0.3)
claims += [{"text": f"Closest named pair {close[1]['name']} / {close[2]['name']} ~{r10(close[0])} m", "source": "map.json", "match": [close[1]["name"], close[2]["name"]], "visual": "minimum over all named pairs"},
           {"text": f"Most isolated named location {lone['name']}, nearest ~{r10(lone_d)} m", "source": "map.json", "match": [lone["name"]], "visual": "maximum nearest-neighbor distance over named locations"},
           {"text": f"Farthest named pair {far[1]['name']} / {far[2]['name']} ~{r10(far[0])} m", "source": "map.json", "match": [far[1]["name"], far[2]["name"]], "visual": "maximum over all named pairs"},
           {"text": f"Closest named location to the middle: {mid['name']}", "source": "map.json", "match": [mid["name"]], "visual": "middle = centroid of the named locations"}]

# ---- recap
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "RECAP", "lines": [f"All {len(named)} named", "locations"]})
ph("Quick recap of all the named locations, clockwise from the north.", 0.25)
names = [p["name"] for p in tour]
for j in range(0, len(names), 3):
    g = names[j:j + 3]
    ph((", ".join(g[:-1]) + ", and " + g[-1] + ".") if j + 3 >= len(names) else ", ".join(g) + ",", 0.2)
claims.append({"text": "Recap of the named locations", "source": "map.json", "match": names})

segs.append({"type": "title", "p": len(phrases), "chapter": "Wrap-up", "kicker": "WHERE ARE YOU DROPPING?", "lines": ["Which spot is", "your new drop?"]})
ph("That's every place on the new map.", 0.2)
ph("Where are you dropping first? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

L = {"title": "Every Place on the New Fortnite Map", "map": "blank",
     "caption": "#EpicPartner Every place on the new Fortnite map, straight from Epic's official map data. Use code BAD in the Item Shop.\n#Fortnite #FortniteMap",
     "claims": claims, "segments": segs}
json.dump(L, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = f"Every Place on the New Fortnite Map 🗺️ All {len(pois)} Spots, Full Tour (v{ver})"
assert len(yt) <= 100, len(yt)
pick = [mid, lone]
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner The new Fortnite map is here 🗺️ version {ver} replaced all {last['count_before']} old places with {len(pois)} new spots. "
                      f"A full tour of all {len(named)} named locations and {len(single)} landmarks with real distances, every Infinite Ruins and Infinity Vault pinned, "
                      "and a quick drop guide. Straight from Epic's official map data.\n\nWhere are you dropping first? 👇\n\n"
                      "Use code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteMap #FortniteNewMap",
           "tags": ["fortnite", "fortnite map", "fortnite new map", "fortnite map tour", "fortnite locations", "fortnite infinite ruins", "fortnite infinity vault"],
           "thumb": {"lines": ["THE NEW"], "big": "MAP", "chip": f"ALL {len(pois)} SPOTS",
                     "pins": [list(W.px(p)) for p in pick],
                     "focus": [sum(W.px(p)[0] for p in pick) / len(pick), sum(W.px(p)[1] for p in pick) / len(pick)]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
man = json.load(open(os.path.join(SRC, "manifest.json")))
for f in ("map.json", "news.json", "build.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
files = [f for f in man["files"] if f["file"] in ("map.json", "news.json", "build.json")]
fetched = next(f["fetched_utc"] for f in files if f["file"] == "map.json")
files.append({"file": "map-history.json", "source": f"Official map places and build per day {hist['first_day']}..{hist['last_day']}",
              "url": "https://fortnite-api.com/v1/map", "fetched_utc": fetched,
              "note": "fetched_utc is today's snapshot; older days are the saved daily snapshots in sources/history/"})
man["files"] = files
json.dump(man, open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

"""Generate long.json, vo.json, post.json and sources/ for "Every Landmark on the Fortnite Map" (v44.10, Dec 30).

    python3 make_landmarks.py        (run from anywhere; reads brand/badroyale/sources/, writes next to this file)

Every unique landmark on the official map (the unnamed-POI landmarks that are not an Infinity Vault or Infinite Ruins),
each pinned, with where it is, its two closest named locations and its closest other landmark. Places, directions and
distances all come from map.json, measured as in new_where.py and the Dec 23 vaults episode (100 map units = 1 meter,
rounded to 10 meters, always said as "about").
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
build = json.load(open(os.path.join(SRC, "build.json")))["data"]["build"]
assert "Release-44.10" in build, build
named = [p for p in pois if ".POI." in p["id"]]
LM = [p for p in pois if ".UnNamedPOI.Landmark." in p["id"] and p["name"] not in ("Infinity Vault", "Infinite Ruins")]
assert len(LM) == 14 and len(named) == 15 and len(pois) == 44, (len(LM), len(named), len(pois))
assert len({p["name"] for p in LM}) == len(LM), "duplicate landmark names"
a = [W.px(p) for p in named]
W.C[0], W.C[1] = sum(x for x, y in a) / len(a), sum(y for x, y in a) / len(a)

NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen"]
SAY = {"v44.10": "version 44 point 10"}


def m(p, q):
    return math.hypot(p["location"]["x"] - q["location"]["x"], p["location"]["y"] - q["location"]["y"]) / 100


def r10(v):
    return int(round(v / 10.0) * 10)


def ang(p):
    x, y = W.px(p)
    return math.degrees(math.atan2(x - W.C[0], W.C[1] - y)) % 360


def where(p):
    return W.direction(*W.px(p)).replace("the island", "the map")


def near(p, pool=None):
    return sorted((q for q in (pool or named) if q is not p), key=lambda q: m(p, q))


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


def overview(ps, name, sub, z=1.0):
    cx = sum(W.px(p)[0] for p in ps) / len(ps)
    cy = sum(W.px(p)[1] for p in ps) / len(ps)
    segs.append({"type": "map", "p": len(phrases), "x": cx, "y": cy, "z": z, "name": name, "sub": sub,
                 "pins": [{"x": W.px(p)[0], "y": W.px(p)[1], "label": ""} for p in ps]})


order = sorted(LM, key=ang)
N = len(LM)

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "EVERY ONE ON THE MAP", "lines": ["Every Landmark", "on the Fortnite Map"]})
ph(f"There are {NUM[N - 1]} unique landmarks on the Fortnite map right now, and most players couldn't point to half of them. Here's every single one.")
segs.append({"type": "stat", "p": len(phrases), "big": str(N), "label": "landmarks on the map"})
ph(f"{N} landmarks, on top of the {NUM[len(named) - 1]} named locations. I'll pin each one on the official map, tell you where it is, "
   "the closest named locations, and the closest other landmark.", 0.4)
claims.append({"text": f"{N} unique landmark POIs (not Infinity Vault / Infinite Ruins) and {len(named)} named location POIs of {len(pois)}",
               "source": "map.json", "match": [p["name"] for p in LM], "visual": "count of UnNamedPOI.Landmark POIs minus vaults and ruins; count of POI.Generic"})
claims.append({"text": "Game build is v44.10", "source": "build.json", "match": ["Release-44.10"]})
overview(LM, f"All {N} landmarks", "the whole map", 0.55)
ph(f"Here they all are at once. We'll go clockwise around the map, starting {where(order[0])}.", 0.4)

# ---- the landmarks, in two halves with the code ask between them
half = (N + 1) // 2
for part, chunk, start in ((1, order[:half], 0), (2, order[half:], half)):
    if part == 1:
        segs.append({"type": "title", "p": len(phrases), "chapter": f"Landmarks 1 to {half}", "kicker": "PART 1", "lines": [f"Landmarks 1 to {half}"]})
        ph(f"Part one: landmarks one to {NUM[half - 1]}.", 0.3)
    else:
        segs.append({"type": "code", "p": len(phrases)})
        ph("Quick one before part two: if you're grabbing anything from the Item Shop, use code BAD. It really helps the channel.", 0.4)
        segs.append({"type": "title", "p": len(phrases), "chapter": f"Landmarks {half + 1} to {N}", "kicker": "PART 2", "lines": [f"Landmarks {half + 1} to {N}"]})
        ph(f"Part two: landmarks {NUM[half]} to {NUM[N - 1]}.", 0.3)
    for j, p in enumerate(chunk):
        i = start + j
        x, y = W.px(p)
        k1, k2 = near(p)[:2]
        l1 = near(p, LM)[0]
        segs.append({"type": "map", "p": len(phrases), "x": x, "y": y, "z": 1.35, "name": p["name"],
                     "sub": f"landmark {i + 1} of {N} · closest: {k1['name']}", "pins": [{"x": x, "y": y, "label": ""}]})
        ph(f"Number {NUM[i]}: {p['name']}, {where(p)}.", 0.2)
        ph(f"The closest named location is {k1['name']}, about {r10(m(p, k1))} meters away, and the next closest is {k2['name']}, about {r10(m(p, k2))}.", 0.25)
        ph(f"The closest other landmark is {l1['name']}, about {r10(m(p, l1)):,} meters away.", 0.55)
        claims.append({"text": f"{p['name']}: {where(p)}, closest named {k1['name']} ~{r10(m(p, k1))} m, next {k2['name']} ~{r10(m(p, k2))} m, "
                               f"closest landmark {l1['name']} ~{r10(m(p, l1))} m",
                       "source": "map.json", "match": [p["name"], k1["name"], k2["name"], l1["name"]],
                       "visual": f"map pixel {W.px(p)}; distances between official POI coordinates"})
    overview(chunk, f"Landmarks {start + 1} to {start + len(chunk)}", "part " + str(part), 0.7)
    ph(f"That's {'the first' if part == 1 else 'the last'} {NUM[len(chunk) - 1]}.", 0.4)

# ---- numbers
segs.append({"type": "title", "p": len(phrases), "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["Landmarks", "by the numbers"]})
ph("A few numbers from all of that.", 0.25)

hug = min(LM, key=lambda p: m(p, near(p)[0]))
x1, y1 = W.px(hug)
segs.append({"type": "map", "p": len(phrases), "x": x1, "y": y1, "z": 1.35, "name": f"Closest to a named location: {hug['name']}",
             "sub": f"about {r10(m(hug, near(hug)[0]))} m from {near(hug)[0]['name']}", "pins": [{"x": x1, "y": y1, "label": ""}]})
ph(f"The landmark closest to a named location is {hug['name']}, only about {r10(m(hug, near(hug)[0]))} meters from {near(hug)[0]['name']}.", 0.3)
claims.append({"text": f"Landmark closest to a named location: {hug['name']} ~{r10(m(hug, near(hug)[0]))} m from {near(hug)[0]['name']}",
               "source": "map.json", "match": [hug["name"], near(hug)[0]["name"]], "visual": "smallest landmark-to-closest-named distance"})

iso = max(LM, key=lambda p: m(p, near(p)[0]))
x1, y1 = W.px(iso)
segs.append({"type": "map", "p": len(phrases), "x": x1, "y": y1, "z": 1.35, "name": f"Most remote: {iso['name']}",
             "sub": f"about {r10(m(iso, near(iso)[0])):,} m from {near(iso)[0]['name']}", "pins": [{"x": x1, "y": y1, "label": ""}]})
ph(f"The most remote is {iso['name']}, {where(iso)}. The closest named location, {near(iso)[0]['name']}, is about {r10(m(iso, near(iso)[0])):,} meters away.", 0.3)
claims.append({"text": f"Most remote landmark: {iso['name']} {where(iso)}, ~{r10(m(iso, near(iso)[0]))} m from {near(iso)[0]['name']}",
               "source": "map.json", "match": [iso["name"], near(iso)[0]["name"]], "visual": "largest landmark-to-closest-named distance"})

pr = min(((m(p, q), p, q) for i, p in enumerate(LM) for q in LM[i + 1:]), key=lambda t: t[0])
x1, y1 = W.px(pr[1]); x2, y2 = W.px(pr[2])
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.35, "name": "Closest pair of landmarks",
             "sub": f"about {r10(pr[0]):,} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"The two landmarks closest to each other are {pr[1]['name']} and {pr[2]['name']}, about {r10(pr[0]):,} meters apart.", 0.3)
claims.append({"text": f"Closest landmark pair: {pr[1]['name']} / {pr[2]['name']} ~{r10(pr[0])} m", "source": "map.json",
               "match": [pr[1]["name"], pr[2]["name"]], "visual": "all landmark-landmark distances between official POI coordinates"})

fr = max(((m(p, q), p, q) for i, p in enumerate(LM) for q in LM[i + 1:]), key=lambda t: t[0])
x1, y1 = W.px(fr[1]); x2, y2 = W.px(fr[2])
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.0, "name": "Farthest apart",
             "sub": f"about {r10(fr[0]):,} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"And the two farthest apart are {fr[1]['name']} and {fr[2]['name']}, about {r10(fr[0]):,} meters from each other.", 0.3)
claims.append({"text": f"Farthest landmark pair: {fr[1]['name']} / {fr[2]['name']} ~{r10(fr[0])} m", "source": "map.json",
               "match": [fr[1]["name"], fr[2]["name"]], "visual": "all landmark-landmark distances between official POI coordinates"})

cnt = {}
for p in LM:
    cnt[near(p)[0]["name"]] = cnt.get(near(p)[0]["name"], 0) + 1
top = max(cnt.values())
tops = sorted(n for n, c in cnt.items() if c == top)
none = sorted(q["name"] for q in named if q["name"] not in cnt)
if len(tops) == 1 and top > 1:
    ph(f"{tops[0]} is the closest named location to {NUM[top - 1]} landmarks, more than any other, "
       f"while {len(none)} of the {len(named)} named locations aren't the closest to any landmark at all.", 0.35)
else:
    ph(f"{len(none)} of the {len(named)} named locations aren't the closest to any landmark at all.", 0.35)
claims.append({"text": f"Closest named location count per landmark: max {tops} with {top}; named locations closest to none: {len(none)} ({none})",
               "source": "map.json", "match": tops, "visual": "closest named POI for each landmark"})

# ---- recap
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": [f"{N} landmarks", "all pinned"]})
overview(LM, f"All {N} landmarks", "every one on the map", 0.55)
ph(f"Quick recap: {NUM[N - 1]} landmarks, from {order[0]['name']} all the way round to {order[-1]['name']}.", 0.25)
ph("Which landmark do you drop at? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

L = {"title": "Every Landmark on the Fortnite Map", "map": "blank",
     "caption": "#EpicPartner Every landmark on the Fortnite map. Use code BAD in the Item Shop.\n#Fortnite #FortniteMap",
     "claims": claims, "segments": segs}
json.dump(L, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = f"Every Landmark on the Fortnite Map 🗺️ All {N} Locations (v44.10)"
assert len(yt) <= 100, len(yt)
BY = {p["name"]: p for p in LM}
pick = [BY["Big Bullseye"], BY["The Hideaway"], BY["Terra-Bull Tractors"]]   # middle of the map: pins near the edges get cut off
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner Every landmark on the Fortnite map 🗺️ all {N} of them, each pinned on the official map with where it is, "
                      "its closest named locations and its closest other landmark, plus the most remote landmark and the closest and farthest pairs.\n\n"
                      "Which landmark do you drop at? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteMap #FortniteLocations",
           "tags": ["fortnite", "fortnite map", "fortnite landmarks", "fortnite landmark locations", "fortnite locations", "fortnite v44.10", "fortnite poi"],
           "thumb": {"lines": ["EVERY"], "big": "LANDMARK", "chip": f"ALL {N} ON THE MAP", "pins": [list(W.px(p)) for p in pick],
                     "focus": [int(sum(W.px(p)[0] for p in pick) / len(pick)), int(sum(W.px(p)[1] for p in pick) / len(pick))]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
man = json.load(open(os.path.join(SRC, "manifest.json")))
for f in ("map.json", "build.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
man["files"] = [f for f in man["files"] if f["file"] in ("map.json", "build.json")]
json.dump(man, open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")
for c in claims:
    print("-", c["text"])

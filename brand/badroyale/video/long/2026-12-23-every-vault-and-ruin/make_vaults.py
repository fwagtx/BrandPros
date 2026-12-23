"""Generate long.json, vo.json, post.json and sources/ for "Every Infinity Vault and Infinite Ruin" (v44.10, Dec 23).

    python3 make_vaults.py        (run from anywhere; reads brand/badroyale/sources/, writes next to this file)

Every Infinity Vault and every Infinite Ruins on the official map, each pinned, with where it is and its closest named
location. The v44.10 update (Dec 18) added one Infinity Vault (6 -> 7): which one is found by comparing the saved Dec 17
and Dec 18 map snapshots. Places, directions and distances all come from map.json, measured as in new_where.py and the
map quiz (100 map units = 1 meter, rounded to 10 meters, always said as "about").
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
VA = [p for p in pois if p["name"] == "Infinity Vault"]
RU = [p for p in pois if p["name"] == "Infinite Ruins"]
assert len(VA) == 7 and len(RU) == 8 and len(pois) == 44, (len(VA), len(RU), len(pois))
a = [W.px(p) for p in named]
W.C[0], W.C[1] = sum(x for x, y in a) / len(a), sum(y for x, y in a) / len(a)

# ---- which vault is new: Dec 17 (v44.00) vs Dec 18 (v44.10) snapshots
H = os.path.join(SRC, "history")
d17 = json.load(open(os.path.join(H, "2026-12-17-map.json")))["data"]["pois"]
d18 = json.load(open(os.path.join(H, "2026-12-18-map.json")))["data"]["pois"]
loc = lambda p: (round(p["location"]["x"]), round(p["location"]["y"]))
v17 = {loc(p) for p in d17 if p["name"] == "Infinity Vault"}
v18 = [p for p in d18 if p["name"] == "Infinity Vault"]
newv = [p for p in v18 if loc(p) not in v17]
assert len(v17) == 6 and len(v18) == 7 and len(newv) == 1, (len(v17), len(v18), len(newv))
NEW = loc(newv[0])
assert NEW in {loc(p) for p in VA}
r17 = {loc(p) for p in d17 if p["name"] == "Infinite Ruins"}
assert r17 == {loc(p) for p in RU}, "ruins moved"

SAY = {"v44.10": "version 44 point 10", "v44.00": "version 44"}
NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen"]


def m(p, q):
    return math.hypot(p["location"]["x"] - q["location"]["x"], p["location"]["y"] - q["location"]["y"]) / 100


def r10(v):
    return int(round(v / 10.0) * 10)


def ang(p):
    x, y = W.px(p)
    return math.degrees(math.atan2(x - W.C[0], W.C[1] - y)) % 360


def where(p):
    return W.direction(*W.px(p)).replace("the island", "the map")


def near(p):
    return min(named, key=lambda q: m(p, q))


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


def spot(p, i, n, kind):
    x, y = W.px(p)
    k = near(p)
    isnew = kind == "Infinity Vault" and loc(p) == NEW
    segs.append({"type": "map", "p": len(phrases), "x": x, "y": y, "z": 1.35, "name": f"{kind} {i + 1} of {n}",
                 "sub": ("NEW in v44.10 · " if isnew else "") + f"closest: {k['name']}", "pins": [{"x": x, "y": y, "label": ""}]})
    lead = f"{kind} number {NUM[i]}"
    ph(f"{lead}, {where(p)}." + (" This is the new one from the v44.10 update!" if isnew else ""), 0.2)
    k2 = sorted(named, key=lambda q: m(p, q))[1]
    ph(f"The closest named location is {k['name']}, about {r10(m(p, k))} meters away, and the next closest is {k2['name']}, about {r10(m(p, k2))}.", 0.6)
    claims.append({"text": f"{kind} #{i + 1}: {where(p)}, closest named {k['name']} ~{r10(m(p, k))} m, next {k2['name']} ~{r10(m(p, k2))} m" + (" (new in 44.10)" if isnew else ""),
                   "source": "map.json", "match": [kind, k["name"], k2["name"]],
                   "visual": f"map pixel {W.px(p)}; distance between official POI coordinates"})


def overview(ps, name, sub, z=1.0):
    cx = sum(W.px(p)[0] for p in ps) / len(ps)
    cy = sum(W.px(p)[1] for p in ps) / len(ps)
    segs.append({"type": "map", "p": len(phrases), "x": cx, "y": cy, "z": z, "name": name, "sub": sub,
                 "pins": [{"x": W.px(p)[0], "y": W.px(p)[1], "label": ""} for p in ps]})


# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "EVERY ONE ON THE MAP", "lines": ["Every Infinity Vault", "and Infinite Ruin"]})
ph(f"There are {NUM[len(VA) - 1]} Infinity Vaults and {NUM[len(RU) - 1]} Infinite Ruins on the Fortnite map right now, and one of the vaults is brand new. Here's every single one.")
segs.append({"type": "stat", "p": len(phrases), "big": str(len(VA) + len(RU)), "label": "spots on the map"})
ph(f"That's {len(VA) + len(RU)} spots in total. I'll pin each one on the official map, tell you where it is, and the closest named location to it.", 0.4)
claims.append({"text": f"{len(VA)} Infinity Vault POIs and {len(RU)} Infinite Ruins POIs of {len(pois)}", "source": "map.json",
               "match": ["Infinity Vault", "Infinite Ruins"], "visual": "count of POIs with each name"})
claims.append({"text": "Game build is v44.10", "source": "build.json", "match": ["Release-44.10"]})

# ---- the update
segs.append({"type": "title", "p": len(phrases), "chapter": "What changed", "kicker": "THE UPDATE", "lines": ["v44.10 added", "one more vault"]})
ph(f"First, what changed. The v44.10 update on December 18th took the map from {len(v17)} Infinity Vaults to {len(v18)}. The Infinite Ruins didn't move: still {len(RU)}.", 0.35)
claims.append({"text": f"Infinity Vaults {len(v17)} on 12-17 -> {len(v18)} on 12-18; Infinite Ruins unchanged", "source": "map-changes.json",
               "match": ["Infinity Vault"], "visual": "POI coordinates compared between the Dec 17 and Dec 18 snapshots"})

# ---- vaults
vo = sorted(VA, key=ang)
segs.append({"type": "title", "p": len(phrases), "chapter": "Infinity Vaults", "kicker": "ROUND 1", "lines": [f"All {len(VA)} Infinity", "Vaults"]})
ph(f"Let's start with the {len(VA)} Infinity Vaults, going clockwise around the map.", 0.3)
for i, p in enumerate(vo):
    spot(p, i, len(VA), "Infinity Vault")
overview(VA, f"All {len(VA)} Infinity Vaults", "the whole map")
ph(f"And there they are, all {NUM[len(VA) - 1]} together.", 0.4)

segs.append({"type": "code", "p": len(phrases)})
ph("Quick one: if you're grabbing anything from the Item Shop, use code BAD. It really helps the channel.", 0.4)

# ---- ruins
ro = sorted(RU, key=ang)
segs.append({"type": "title", "p": len(phrases), "chapter": "Infinite Ruins", "kicker": "ROUND 2", "lines": [f"All {len(RU)} Infinite", "Ruins"]})
ph(f"Now the {len(RU)} Infinite Ruins, clockwise again.", 0.3)
for i, p in enumerate(ro):
    spot(p, i, len(RU), "Infinite Ruins")
overview(RU, f"All {len(RU)} Infinite Ruins", "the whole map")
ph(f"All {NUM[len(RU) - 1]} Infinite Ruins.", 0.4)

# ---- numbers
segs.append({"type": "title", "p": len(phrases), "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["Vaults and Ruins", "by the numbers"]})
ph("A few numbers from all of that.", 0.25)
pairs = sorted(((m(v, r), v, r) for v in VA for r in RU), key=lambda t: t[0])
d1, v1, rr1 = pairs[0]
x1, y1 = W.px(v1); x2, y2 = W.px(rr1)
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.35, "name": "Closest Vault + Ruins",
             "sub": f"about {r10(d1)} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"The closest Infinity Vault and Infinite Ruins are only about {r10(d1)} meters apart, {where(v1)}, by {near(v1)['name']}.", 0.3)
claims.append({"text": f"Closest vault/ruins pair ~{r10(d1)} m, vault near {near(v1)['name']}", "source": "map.json",
               "match": ["Infinity Vault", "Infinite Ruins", near(v1)["name"]], "visual": "all vault-ruins distances between official POI coordinates"})
cnt = {}
for p in VA + RU:
    cnt[near(p)["name"]] = cnt.get(near(p)["name"], 0) + 1
top = max(cnt.values())
tops = sorted(n for n, c in cnt.items() if c == top)
close = sorted({near(v)["name"] for v in VA if m(v, near(v)) <= 150})
ph(f"Want a vault right next to a named location? {len(close)} of them are within about 150 meters of one: " + ", ".join(close[:-1]) + f" and {close[-1]}.", 0.3)
claims.append({"text": f"Vaults within 150 m of their closest named location: {close}", "source": "map.json", "match": close,
               "visual": "distance from each Infinity Vault to its closest named POI"})
assert len(tops) == 1, tops
ph(f"{tops[0]} is the closest named location to {NUM[top - 1]} of them, more than any other.", 0.25)
iso = max(VA + RU, key=lambda p: m(p, near(p)))
x1, y1 = W.px(iso)
segs.append({"type": "map", "p": len(phrases), "x": x1, "y": y1, "z": 1.35, "name": f"Most remote: {iso['name']}",
             "sub": f"about {r10(m(iso, near(iso)))} m from {near(iso)['name']}", "pins": [{"x": x1, "y": y1, "label": ""}]})
ph(f"The most remote one is an {iso['name']}, {where(iso)}. The closest named location, {near(iso)['name']}, is about {r10(m(iso, near(iso)))} meters away.", 0.25)
claims.append({"text": f"Most remote: {iso['name']} {where(iso)}, {r10(m(iso, near(iso)))} m from {near(iso)['name']}", "source": "map.json",
               "match": [iso["name"], near(iso)["name"]], "visual": "largest distance to the closest named POI"})
fv = max(((m(p, q), p, q) for i, p in enumerate(VA) for q in VA[i + 1:]), key=lambda t: t[0])
x1, y1 = W.px(fv[1]); x2, y2 = W.px(fv[2])
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.0, "name": "Farthest apart vaults",
             "sub": f"about {r10(fv[0]):,} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"And the two Infinity Vaults farthest apart, by {near(fv[1])['name']} and by {near(fv[2])['name']}, are about {r10(fv[0]):,} meters from each other.", 0.35)
claims.append({"text": f"Farthest vault pair ~{r10(fv[0])} m, by {near(fv[1])['name']} / {near(fv[2])['name']}", "source": "map.json",
               "match": ["Infinity Vault", near(fv[1])["name"], near(fv[2])["name"]], "visual": "all vault-vault distances between official POI coordinates"})
claims.append({"text": f"Most vaults/ruins by closest named location: {tops} with {top}", "source": "map.json", "match": tops,
               "visual": "closest named POI for each vault and ruins"})

# ---- recap
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": [f"{len(VA)} Vaults", f"{len(RU)} Ruins"]})
overview(VA + RU, f"{len(VA)} Vaults + {len(RU)} Ruins", "every one on the map")
ph(f"Quick recap. {NUM[len(VA) - 1].capitalize()} Infinity Vaults, one of them new in v44.10, and {NUM[len(RU) - 1]} Infinite Ruins, {len(VA) + len(RU)} spots in all.", 0.25)
ph("Which one do you drop at first? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

L = {"title": "Every Infinity Vault and Infinite Ruin", "map": "blank",
     "caption": "#EpicPartner Every Infinity Vault and Infinite Ruins on the Fortnite map. Use code BAD in the Item Shop.\n#Fortnite #FortniteMap",
     "claims": claims, "segments": segs}
json.dump(L, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = f"Every Infinity Vault & Infinite Ruin on the Fortnite Map 🗺️ All {len(VA) + len(RU)} Locations (v44.10)"
assert len(yt) <= 100, len(yt)
pick = [p for p in VA if loc(p) == NEW] + [p for p in vo if loc(p) != NEW][:2]
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner Every Infinity Vault and every Infinite Ruins on the Fortnite map 🗺️ all {len(VA)} vaults (one of them new in the v44.10 update) "
                      f"and all {len(RU)} Infinite Ruins, each pinned on the official map with where it is and the closest named location.\n\n"
                      "Which one do you drop at first? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteMap #FortniteLocations",
           "tags": ["fortnite", "fortnite map", "infinity vault", "infinity vault locations", "infinite ruins", "fortnite locations", "fortnite v44.10", "fortnite poi"],
           "thumb": {"lines": ["EVERY"], "big": "VAULT", "chip": f"+{len(RU)} INFINITE RUINS", "pins": [list(W.px(p)) for p in pick],
                     "focus": [int(sum(W.px(p)[0] for p in pick) / len(pick)), int(sum(W.px(p)[1] for p in pick) / len(pick))]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
man = json.load(open(os.path.join(SRC, "manifest.json")))
for f in ("map.json", "build.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
mf = next(f for f in man["files"] if f["file"] == "map.json")
man["files"] = [f for f in man["files"] if f["file"] in ("map.json", "build.json")]
json.dump({"note": "Infinity Vault and Infinite Ruins POI coordinates in the snapshots saved by fetch_sources.py on 2026-12-17 (v44.00) and "
                   "2026-12-18 (v44.10); one Infinity Vault was added, the Infinite Ruins are unchanged.",
           "infinity_vaults_2026_12_17": sorted(v17), "infinity_vaults_2026_12_18": sorted(loc(p) for p in v18), "new_vault": NEW,
           "infinite_ruins": sorted(r17)},
          open(os.path.join(HERE, "sources", "map-changes.json"), "w"), indent=1, ensure_ascii=False)
man["files"].append({"file": "map-changes.json", "source": "Infinity Vault / Infinite Ruins coordinates: saved 2026-12-17 and 2026-12-18 snapshots (brand/badroyale/sources/history/)",
                     "url": mf["url"], "fetched_utc": mf["fetched_utc"],
                     "note": "fetched_utc is today's map fetch; the Dec 17 and Dec 18 coordinates are the saved snapshots of those days"})
json.dump(man, open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

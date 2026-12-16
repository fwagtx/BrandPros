"""Generate long.json, vo.json, post.json and sources/ for the v44.00 map quiz (Dec 16) from the official map data.

    python3 make_quiz.py        (run from anywhere; reads brand/badroyale/sources/, writes next to this file)

Each place is pinned on the unlabeled official map; the viewer guesses, then the name is revealed. Round 1: the 14 named
locations. Round 2: the 14 one-of-a-kind landmarks. Bonus: how many Infinite Ruins and Infinity Vaults (the repeated
landmarks), then the closest and farthest pair. Places, types, directions and distances all come from map.json, measured
as in new_where.py and the earlier quizzes (100 map units = 1 meter, rounded to 10 meters, always said as "about").
"""
import json
import math
import os
import shutil
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(BR, "sources")
sys.path.insert(0, os.path.join(BR, "auto"))
import new_where as W  # noqa: E402

pois = json.load(open(os.path.join(SRC, "map.json")))["data"]["pois"]
build = json.load(open(os.path.join(SRC, "build.json")))["data"]["build"]
assert "Release-44.00" in build, build
named = [p for p in pois if ".POI." in p["id"]]
marks = [p for p in pois if ".POI." not in p["id"]]
cnt = Counter(p["name"] for p in marks)
multi = {n: [p for p in marks if p["name"] == n] for n, c in cnt.items() if c > 1}
single = [p for p in marks if cnt[p["name"]] == 1]
assert sorted(multi) == ["Infinite Ruins", "Infinity Vault"] and len(multi["Infinite Ruins"]) == 8 and len(multi["Infinity Vault"]) == 6, multi.keys()
assert len(named) == 14 and len(single) == 14 and len(pois) == 42
a = [W.px(p) for p in named]
W.C[0], W.C[1] = sum(x for x, y in a) / len(a), sum(y for x, y in a) / len(a)
SAY = {"v44.00": "version 44"}
NUM = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
       "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty-one", "twenty-two",
       "twenty-three", "twenty-four", "twenty-five", "twenty-six", "twenty-seven", "twenty-eight"]


def m(p, q):
    return math.hypot(p["location"]["x"] - q["location"]["x"], p["location"]["y"] - q["location"]["y"]) / 100


def r10(v):
    return int(round(v / 10.0) * 10)


def ang(p):
    x, y = W.px(p)
    return math.degrees(math.atan2(x - W.C[0], W.C[1] - y)) % 360


def where(p):
    return W.direction(*W.px(p)).replace("the island", "the map")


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


def pin(p, z, name, sub, label):
    x, y = W.px(p)
    return {"type": "map", "p": len(phrases), "x": x, "y": y, "z": z, "name": name, "sub": sub, "pins": [{"x": x, "y": y, "label": label}]}


quiz = named + single
total = len(quiz)
seen = []


def question(i, p, kind):
    segs.append(pin(p, 1.0, f"Place {i + 1} of {total}", f"{kind} · {where(p)}", "?"))
    ph(f"Number {NUM[i]}. A {kind.lower()}, {where(p)}.", 0.2)
    nn = sorted([q for q in named if q is not p], key=lambda q: m(p, q))
    got = [q for q in nn[:2] if q in seen]
    if got:
        ph(f"Hint: it's about {r10(m(p, got[0]))} meters from {got[0]['name']}, which you already got.", 0.2)
        claims.append({"text": f"{p['name']} ~{r10(m(p, got[0]))} m from {got[0]['name']}", "source": "map.json",
                       "match": [p["name"], got[0]["name"]], "visual": "distance between official POI coordinates"})
    ph("Three, two, one.", 1.0)
    segs.append(pin(p, 1.35, p["name"], kind, ""))
    ph(f"It's {p['name']}!", 0.25)
    k = nn[1] if got and got[0] is nn[0] else nn[0]
    rank = "closest" if k is nn[0] else "second closest"
    noun = "named location" if kind == "Landmark" else "named neighbor"
    ph(f"Its {rank} {noun} is {k['name']}, about {r10(m(p, k))} meters away.", 0.35)
    claims.append({"text": f"{p['name']}: {kind.lower()}, {where(p)}, {rank} named {k['name']} ~{r10(m(p, k))} m",
                   "source": "map.json", "match": [p["name"], k["name"]],
                   "visual": f"map pixel {W.px(p)}; unlabeled official map; distances between official POI coordinates"})
    seen.append(p)


# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "MAP QUIZ", "lines": ["Can you name every", "place on the new map?"]})
ph(f"Can you name every place on the new Fortnite map? Here are all {total} of them, with no labels.")
segs.append({"type": "stat", "p": 1, "big": str(total), "label": "places to guess"})
ph(f"The official map has {len(named)} named locations and {len(single)} one-of-a-kind landmarks, plus some repeats we'll get to in the bonus round.", 0.25)
ph("I'll pin a spot, give you a moment, then reveal it. Keep score, and tell me how you did at the end!", 0.4)
claims.append({"text": f"{len(pois)} POIs: {len(named)} named, {len(single)} single landmarks, 8 Infinite Ruins, 6 Infinity Vaults", "source": "map.json",
               "match": [p["name"] for p in pois], "visual": f"{len(named)} ids with .POI., {len(marks)} UnNamedPOI ids"})
claims.append({"text": "Game build is v44.00", "source": "build.json", "match": ["Release-44.00"]})

# ---- the map is brand new (Dec 5 snapshot vs today)
old = json.load(open(os.path.join(SRC, "history", "2026-12-05-map.json")))["data"]["pois"]
on, nn_ = {p["name"] for p in old}, {p["name"] for p in pois}
assert not (on & nn_) and len(on) == 16, on & nn_
segs.append({"type": "title", "p": len(phrases), "kicker": "NEW MAP", "lines": ["Every answer", "is new"]})
ph(f"Heads up if you took my last map quiz: the whole map changed with v44.00. Not one of the {len(on)} old place names is still on it, so you can't just remember the old answers.", 0.35)
claims.append({"text": f"No overlap between the {len(on)} Dec 5 names and today's names", "source": "map-changes.json",
               "match": sorted(on)[:3], "visual": "set intersection of POI names, Dec 5 snapshot vs today, is empty"})

# ---- round 1: named locations, hopping around the map
ring = sorted(named, key=ang)
order = [ring[(k * 3) % len(ring)] for k in range(len(ring))]
assert len({id(p) for p in order}) == len(named)
segs.append({"type": "title", "p": len(phrases), "chapter": "Round 1: named locations", "kicker": "ROUND 1", "lines": [f"The {len(named)} named", "locations"]})
ph(f"Round one: the {len(named)} named locations. These are the big ones, so let's see how you do.", 0.3)
for i, p in enumerate(order):
    question(i, p, "Named location")

segs.append({"type": "code", "p": len(phrases)})
ph("Halfway check: if you're grabbing anything from the Item Shop, use code BAD. It really helps the channel.", 0.4)

# ---- round 2: landmarks
segs.append({"type": "title", "p": len(phrases), "chapter": "Round 2: landmarks", "kicker": "ROUND 2", "lines": [f"The {len(single)} landmarks"]})
ph(f"Round two: the {len(single)} landmarks. These are smaller, so they're harder.", 0.3)
for j, p in enumerate(sorted(single, key=ang, reverse=True)):
    question(len(named) + j, p, "Landmark")

# ---- bonus: repeats, then closest and farthest pair
segs.append({"type": "title", "p": len(phrases), "chapter": "Bonus round", "kicker": "BONUS ROUND", "lines": ["Three bonus", "questions"]})
ph("Bonus round, three quick ones.", 0.2)
ph("Two landmarks show up more than once on this map: the Infinite Ruins and the Infinity Vaults. How many of each are there?", 0.2)
ph("Three, two, one.", 1.0)
rr, vv = multi["Infinite Ruins"], multi["Infinity Vault"]
cx = sum(W.px(p)[0] for p in rr + vv) / len(rr + vv)
cy = sum(W.px(p)[1] for p in rr + vv) / len(rr + vv)
segs.append({"type": "map", "p": len(phrases), "x": cx, "y": cy, "z": 1.0, "name": f"{len(rr)} Ruins + {len(vv)} Vaults",
             "sub": "Infinite Ruins · Infinity Vaults", "pins": [{"x": W.px(p)[0], "y": W.px(p)[1], "label": ""} for p in rr + vv]})
ph(f"{NUM[len(rr) - 1].capitalize()} Infinite Ruins and {NUM[len(vv) - 1]} Infinity Vaults.", 0.3)
claims.append({"text": f"{len(rr)} Infinite Ruins, {len(vv)} Infinity Vault POIs", "source": "map.json", "match": ["Infinite Ruins", "Infinity Vault"],
               "visual": "count of POIs with each name"})
pairs = sorted(((m(p, q), p, q) for i, p in enumerate(quiz) for q in quiz[i + 1:]), key=lambda t: t[0])
(d1, a1, b1), (d2, a2, b2) = pairs[0], pairs[-1]
ph("Next: which two places from the quiz are the closest together?", 0.2)
ph("Three, two, one.", 1.0)
x1, y1 = W.px(a1); x2, y2 = W.px(b1)
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.35, "name": f"{a1['name']} + {b1['name']}",
             "sub": f"about {r10(d1)} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"It's {a1['name']} and {b1['name']}, only about {r10(d1)} meters apart.", 0.3)
ph("And which two are the farthest apart?", 0.2)
ph("Three, two, one.", 1.0)
x1, y1 = W.px(a2); x2, y2 = W.px(b2)
segs.append({"type": "map", "p": len(phrases), "x": (x1 + x2) / 2, "y": (y1 + y2) / 2, "z": 1.0, "name": f"{a2['name']} + {b2['name']}",
             "sub": f"about {r10(d2)} m apart", "pins": [{"x": x1, "y": y1, "label": ""}, {"x": x2, "y": y2, "label": ""}]})
ph(f"{a2['name']} and {b2['name']}, about {r10(d2):,} meters apart, corner to corner.", 0.35)
claims.append({"text": f"Closest quiz pair {a1['name']} / {b1['name']} ~{r10(d1)} m; farthest {a2['name']} / {b2['name']} ~{r10(d2)} m",
               "source": "map.json", "match": [a1["name"], b1["name"], a2["name"], b2["name"]], "visual": "all pairwise distances between official POI coordinates"})

# ---- score
segs.append({"type": "title", "p": len(phrases), "chapter": "Your score", "kicker": "YOUR SCORE", "lines": [f"How many out", f"of {total}?"]})
ph(f"That's all {total}. So, how many did you get?", 0.25)
ph(f"All {total}? You know the new map better than most.", 0.2)
ph("Fifteen or more is a solid score this early in the season, and bonus points if you nailed the bonus round.", 0.2)
ph("Under fifteen? Time to drop in and explore.", 0.3)
ph("Tell me your score in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

L = {"title": "Fortnite Map Quiz", "map": "blank",
     "caption": "#EpicPartner Can you name every place on the new Fortnite map? Use code BAD in the Item Shop.\n#Fortnite #FortniteMap",
     "claims": claims, "segments": segs}
json.dump(L, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
pick = order[:2]
yt = f"Can You Name Every Place on the NEW Fortnite Map? 🗺️ Map Quiz (All {total} Spots, v44.00)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner Fortnite map quiz 🗺️ every place on the brand new v44.00 map, pinned on the official map with the labels hidden. "
                      f"All {len(named)} named locations, all {len(single)} one-of-a-kind landmarks, and a bonus round with the Infinite Ruins, "
                      f"the Infinity Vaults and the closest and farthest spots. Guess each one before the reveal and keep score!\n\n"
                      f"How many out of {total} did you get? 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteMap #FortniteQuiz",
           "tags": ["fortnite", "fortnite map", "fortnite map quiz", "fortnite quiz", "fortnite new map", "fortnite v44.00", "fortnite locations", "fortnite poi"],
           "thumb": {"lines": ["CAN YOU", "NAME ALL"], "big": f"{total}?", "chip": "NEW MAP QUIZ", "pins": [list(W.px(p)) for p in pick],
                     "focus": [int(sum(W.px(p)[0] for p in pick) / len(pick)), int(sum(W.px(p)[1] for p in pick) / len(pick))]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
man = json.load(open(os.path.join(SRC, "manifest.json")))
for f in ("map.json", "build.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
mf = next(f for f in man["files"] if f["file"] == "map.json")
man["files"] = [f for f in man["files"] if f["file"] in ("map.json", "build.json")]
json.dump({"note": "Map POI names in the snapshot saved by fetch_sources.py on 2026-12-05 (v43.11, the last day of the old map) and in "
                   "today's map.json; no name is in both.",
           "snapshot_2026_12_05": sorted(on), "today": sorted(nn_), "shared": sorted(on & nn_)},
          open(os.path.join(HERE, "sources", "map-changes.json"), "w"), indent=1, ensure_ascii=False)
man["files"].append({"file": "map-changes.json", "source": "Map POI names: saved 2026-12-05 snapshot (brand/badroyale/sources/history/2026-12-05-map.json) vs today",
                     "url": mf["url"], "fetched_utc": mf["fetched_utc"],
                     "note": "fetched_utc is today's map fetch; the Dec 5 names are the saved snapshot of that day"})
json.dump(man, open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

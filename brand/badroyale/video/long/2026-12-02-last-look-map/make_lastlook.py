"""Generate the "Last look at the map before December 5" long video: the Dec 5 news tiles, how the map got here (daily snapshots), every place, drop guide.

    python3 make_lastlook.py        (run from anywhere; reads brand/badroyale/sources/, writes next to this file)

Every place, direction and distance comes from map.json: directions are measured from the middle of the named
locations (as new_where.py does), distances are straight lines between POI coordinates (100 map units = 1 meter),
rounded to the nearest 10 meters and always said as "about".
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
SAY = {"The $.$. Rocky": "The S S Rocky", "43.00": "43 point oh oh"}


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


end_t = next(t for t in news if t["title"] == "Chapter End Event on Saturday, 12/5")
era_t = next(t for t in news if t["title"] == "A New Era Begins")
build = json.load(open(os.path.join(SRC, "build.json")))["data"]["build"]
ver = build.split("Release-")[1].split("-")[0]

# ---- the map's story from the saved daily snapshots, folded into one source file
import glob
snaps = {}
for f in sorted(glob.glob(os.path.join(SRC, "history", "*-map.json"))):
    snaps[os.path.basename(f)[:10]] = sorted(p["name"] for p in json.load(open(f))["data"]["pois"])
builds = {}
for f in sorted(glob.glob(os.path.join(SRC, "history", "*-build.json"))):
    builds[os.path.basename(f)[:10]] = json.load(open(f))["data"]["build"].split("Release-")[1].split("-")[0]
changes, prev_d = [], None
for d in sorted(snaps):
    if prev_d and snaps[d] != snaps[prev_d]:
        changes.append({"date": d, "build": builds.get(d), "added": sorted(set(snaps[d]) - set(snaps[prev_d])),
                        "removed": sorted(set(snaps[prev_d]) - set(snaps[d])), "count_after": len(snaps[d])})
    prev_d = d
hist = {"note": "Daily snapshots of Epic's official map places (sources/history/*-map.json) and game build (*-build.json); "
                "changes = days the list of places differed from the day before.",
        "first_day": min(snaps), "last_day": max(snaps), "changes": changes, "builds_by_day": builds, "places_today": snaps[max(snaps)]}
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
json.dump(hist, open(os.path.join(HERE, "sources", "map-history.json"), "w"), indent=1, ensure_ascii=False)
assert [c["date"] for c in changes] == ["2026-11-02", "2026-11-12"], changes
c1, c2 = changes
assert c1["build"] == "43.00" and c2["build"] == "43.10" and len(c1["added"]) == 17 and c2["count_after"] == len(pois)
v4311 = min(d for d, b in builds.items() if b == ver)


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
segs.append({"type": "title", "p": 0, "kicker": "BEFORE DEC 5", "lines": ["Last look at", "the Fortnite map"]})
ph("Battle Royale Chapter 7 ends this Saturday, December 5th. So here's a last look at the map, every place on it, before December 5th.")
segs.append({"type": "stat", "p": 1, "big": str(len(pois)), "label": "places on the official map"})
ph(f"There are {len(pois)} places on the official map today: {len(named)} named locations and {len(marks)} landmarks.")
ph("Everything here comes straight from Epic's official map data and in-game news. Let's go!", 0.4)
claims += [{"text": f"{len(pois)} places on the map: {len(named)} named locations, {len(marks)} landmarks", "source": "map.json",
            "match": [p["name"] for p in pois], "visual": f"{len(named)} ids with .POI., {len(marks)} UnNamedPOI ids"},
           {"text": f"Game build is v{ver}", "source": "build.json", "match": [f"Release-{ver}"]}]

# ---- the news
quote("Chapter End Event on Saturday, 12/5",
      ["Time's almost up.", "Join Hope, Jonesy, and more of reality's heroes for the epic conclusion of Battle Royale Chapter 7"],
      "Here's what Epic's in-game news says.")
segs[-1]["chapter"] = "The news"
quote("A New Era Begins", ["Battle Royale is evolving!", "Prepare for Infinite, coming December 5."], "And a second tile, right next to it.")
ph("So December 5th is the date. Until then, this is the island.", 0.4)

# ---- how this island got here
segs.append({"type": "title", "p": len(phrases), "chapter": "How this map got here", "kicker": "THE STORY SO FAR", "lines": ["How this map", "got here"]})
ph("First, how this map got here, from our daily snapshots of the official map.", 0.3)
segs.append({"type": "stat", "p": len(phrases), "big": str(len(c1["added"])), "label": f"new places on {day(c1['date']).replace('November', 'Nov')}"})
ph(f"On {day(c1['date'])}, with version {c1['build']}, the whole map changed: {len(c1['added'])} new places replaced all {len(c1['removed'])} old ones.", 0.25)
ph(f"Then on {day(c2['date'])}, with version {c2['build']}, " + " and ".join(c2["added"]) + " showed up, and " +
   ", ".join(c2["removed"][:-1]) + f" and {c2['removed'][-1]} were gone.", 0.25)
ph(f"Version {ver} arrived on {day(v4311)}, and the places stayed the same. That's how we got to today's {len(pois)}.", 0.4)
claims += [{"text": f"{c1['date']}: build {c1['build']}, {len(c1['added'])} places added, {len(c1['removed'])} removed", "source": "map-history.json",
            "match": [f'"date": "{c1["date"]}"', f'"build": "{c1["build"]}"'] + c1["added"]},
           {"text": f"{c2['date']}: build {c2['build']}, added {c2['added']}, removed {c2['removed']}", "source": "map-history.json",
            "match": [f'"date": "{c2["date"]}"', f'"build": "{c2["build"]}"'] + c2["added"] + c2["removed"]},
           {"text": f"{ver} from {v4311}, no place changes after {c2['date']}", "source": "map-history.json", "match": [f'"{v4311}": "{ver}"']}]

NEWS_LINE = {}

# ---- part 1: named locations, clockwise from the north
tour = sorted(named, key=ang)
segs.append({"type": "title", "p": len(phrases), "chapter": f"{len(named)} named locations", "kicker": "PART 1", "lines": [f"The {len(named)} named", "locations"]})
ph(f"Part one: the {len(named)} named locations.", 0.3)
opener = ["First up, {n}, {w}.", "Next, {n}, {w}.", "{n} is {w}.", "Then {n}, {w}.", "After that, {n}, {w}.", "Keep going and you hit {n}, {w}."]
for i, p in enumerate(tour):
    segs.append(pin(p, 1.35, "Named location"))
    ph(opener[0 if i == 0 else 1 + (i - 1) % 5].format(n=p["name"], w=where(p)), 0.2)
    nn = sorted([q for q in named if q is not p], key=lambda q: m(p, q))
    ph(f"Its closest neighbors are {nn[0]['name']} and {nn[1]['name']}.", 0.25)
    claims.append({"text": f"{p['name']}: named location, {where(p)}, closest {nn[0]['name']}, then {nn[1]['name']}",
                   "source": "map.json", "match": [p["name"], nn[0]["name"], nn[1]["name"]],
                   "visual": f"map pixel {W.px(p)}; distances between official POI coordinates"})
    lm = [k for k in marks if min(named, key=lambda q: m(k, q)) is p]
    for k in lm:
        ph(f"Landmark nearby: {k['name']}, about {r10(m(p, k))} meters away.", 0.25)
        claims.append({"text": f"{k['name']} ~{r10(m(p, k))} m from {p['name']}", "source": "map.json", "match": [k["name"], p["name"]], "visual": "distance between official POI coordinates"})
    if p["name"] in NEWS_LINE:
        ph(NEWS_LINE[p["name"]], 0.25)
    if i < len(tour) - 1:
        q = tour[i + 1]
        ph(f"Next stop: {q['name']}, about {r10(m(p, q))} meters to the {compass(p, q)}.", 0.3)
        claims.append({"text": f"{p['name']} to {q['name']}: ~{r10(m(p, q))} m {compass(p, q)}", "source": "map.json", "match": [p["name"], q["name"]],
                       "visual": "distance and compass bearing between official POI coordinates"})

segs.append({"type": "code", "p": len(phrases)})
ph("Quick one: if you're grabbing anything from the Item Shop, use code BAD. It really helps the channel.", 0.4)

# ---- part 2: landmarks
segs.append({"type": "title", "p": len(phrases), "chapter": f"{len(marks)} landmarks", "kicker": "PART 2", "lines": [f"The {len(marks)} landmarks"]})
ph(f"Part two: the {len(marks)} landmarks.", 0.3)
for i, p in enumerate(sorted(marks, key=ang)):
    segs.append(pin(p, 1.5, "Landmark"))
    ph(opener[0 if i == 0 else i % 5 + 1].format(n=p["name"], w=where(p)), 0.2)
    nn = sorted(named, key=lambda q: m(p, q))
    d0 = r10(m(p, nn[0]))
    ph(f"It's about {d0} meters from {nn[0]['name']}, the closest named location." if d0 > 50 else f"It sits right at {nn[0]['name']}, only about {d0} meters away.", 0.25)
    claims.append({"text": f"{p['name']}: landmark, {where(p)}, closest named {nn[0]['name']} ~{d0} m", "source": "map.json", "match": [p["name"], nn[0]["name"]],
                   "visual": f"map pixel {W.px(p)}; distances between official POI coordinates"})
    if p["name"] in NEWS_LINE:
        ph(NEWS_LINE[p["name"]], 0.25)

# ---- part 3: drop guide from the distances
pairs = [(m(p, q), p, q) for i, p in enumerate(named) for q in named[i + 1:]]
close, far = min(pairs, key=lambda t: t[0]), max(pairs, key=lambda t: t[0])
lone = max(named, key=lambda p: min(m(p, q) for q in named if q is not p))
lone_d = min(m(lone, q) for q in named if q is not lone)
mid = min(named, key=lambda p: math.hypot(W.px(p)[0] - W.C[0], W.px(p)[1] - W.C[1]))


def pair_seg(p, q, title, sub):
    (x0, y0), (x1, y1) = W.px(p), W.px(q)
    return {"type": "map", "p": len(phrases), "x": round((x0 + x1) / 2, 1), "y": round((y0 + y1) / 2, 1), "z": 1.1 if m(p, q) < 500 else 0.62,
            "name": title, "sub": sub, "pins": [{"x": x0, "y": y0, "label": ""}, {"x": x1, "y": y1, "label": ""}]}


segs.append({"type": "title", "p": len(phrases), "chapter": "Drop guide", "kicker": "PART 3", "lines": ["Drop guide"]})
ph("Part three: a quick drop guide, from the same map data.", 0.3)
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

# ---- recap in tour order
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "RECAP", "lines": [f"All {len(named)} named", "locations"]})
ph("Quick recap of all the named locations, clockwise from the north.", 0.25)
names = [p["name"] for p in tour]
for j in range(0, len(names), 3):
    g = names[j:j + 3]
    ph((", ".join(g[:-1]) + ", and " + g[-1] + ("." if j + 3 >= len(names) else ",")) if j + 3 >= len(names) else ", ".join(g) + ",", 0.2)
claims.append({"text": "Recap of the named locations", "source": "map.json", "match": names})

# ---- wrap-up
segs.append({"type": "title", "p": len(phrases), "chapter": "Wrap-up", "kicker": "SEE YOU DEC 5", "lines": ["Which spot will", "you miss most?"]})
ph(f"That's every place on the map, one last time before December 5th.", 0.2)
ph("Which spot will you miss the most? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

L = {"title": "Last Look at the Fortnite Map Before December 5", "map": "blank",
     "caption": "#EpicPartner A last look at every place on the Fortnite map before Chapter 7 ends on December 5. Use code BAD in the Item Shop.\n#Fortnite #FortniteMap",
     "claims": claims, "segments": segs}
json.dump(L, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = f"Last Look at the Fortnite Map Before Chapter 7 Ends 🗺️ All {len(pois)} Spots (Dec 5)"
assert len(yt) <= 100, len(yt)
pick = [mid, lone, close[1]]
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner Battle Royale Chapter 7 ends on Saturday, December 5 🗺️ so here's a last look at the map: what Epic's in-game news says, "
                      f"how this island got here ({len(c1['added'])} new places on Nov 2, then {', '.join(c2['added'])} in on Nov 12), "
                      f"a full tour of all {len(named)} named locations and all {len(marks)} landmarks with real distances, and a quick drop guide. "
                      "Straight from Epic's official map data.\n\nWhich spot will you miss the most? 👇\n\n"
                      "Use code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteMap #FortniteChapter7",
           "tags": ["fortnite", "fortnite map", "fortnite map tour", "fortnite chapter 7", "fortnite chapter end event", "fortnite december 5", "fortnite locations"],
           "thumb": {"lines": ["LAST LOOK", "AT THE"], "big": "MAP", "chip": "BEFORE DEC 5",
                     "pins": [list(W.px(p)) for p in pick],
                     "focus": [sum(W.px(p)[0] for p in pick) / 3, sum(W.px(p)[1] for p in pick) / 3]}},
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

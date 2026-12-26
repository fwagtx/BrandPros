"""Generate the "Fortnite This Week" long video (Dec 20 - Dec 26) from the saved daily sources.

    python3 make_week_news.py      (writes long.json, vo.json, post.json, sources/, img/ next to this file)

News: Winterfest kept going (Snaffle Outfit from four presents, Drop Day on December 24 with Frozen Sprite variants),
Doctor Doom vs the Avengers in Reload, Double XP and Infinite Hours again this Saturday, no update this week (same build,
same 44 map places), and the tiles that came and went. Every tile quoted word for word. Shop: the collab bundles that
went live this week, with prices, from the Item Shop archive (shop/archive/<day>.json). All folded into
sources/week-news.json. Outfit art from fortnite-api.com cosmetics search (pictures only, no facts).
"""
import glob
import json
import os
import shutil
import urllib.parse
import urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
BR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(BR, "sources")
HIST = os.path.join(SRC, "history")
FIRST, LAST, BEFORE = "2026-12-20", "2026-12-26", "2026-12-19"
PREV = ("2026-12-18", "2026-12-19")          # last weekend, for "Double XP is back"
PICKS = ["Tfue Bundle", "Family Guy Bundle", "Holiday Kim K Bundle", "HappyHappyGal's Locker Bundle",
         "Smiling Friends Bundle", "Kim Kardashian Bundle", "Murder Drones Bundle", "KPop Demon Hunters Bundle",
         "Titan Wonderland Bundle", "Rugged Beast Boy & Winter Warmth Raven Bundle", "Mikasa & Levi Bundle",
         "Hulk Bundle", "Brand New Day Bundle", "Celebration of Hogwarts Bundle"]
SAY = {" & ": " and ", "v44.10": "version 44 point 10", "44.10": "44 point 10", "’": "'", "HappyHappyGal's": "Happy Happy Gal's",
       "2-4 PM ET and 9-11 PM ET": "2 to 4 PM and 9 to 11 PM Eastern", "9 AM ET": "9 AM Eastern", "KPop": "K-pop",
       "Drizzy": "Drizzy", "Snaffle": "Snaffle"}

# shop listing name -> cosmetics name, for the picture lookup only (both Smiling Friends set)
ART_NAME = {"Allan Red": "Allan", "Charlie Dompler": "Charlie"}

# ---- week file
tiles, builds, places = {}, {}, {}
prev_tiles = {}
for f in sorted(glob.glob(os.path.join(HIST, "*-news.json"))):
    d = os.path.basename(f)[:10]
    for t in json.load(open(f))["data"]["br"]["motds"]:
        if FIRST <= d < LAST:
            tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})["days"].append(d)
        if d in PREV:
            prev_tiles.setdefault(t["title"], []).append(d)
AM = os.path.join(HERE, "sources", "news-1113utc.json")   # today's 11:14 UTC snapshot
for t in json.load(open(AM))["data"]["br"]["motds"]:
    e = tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})
    if LAST not in e["days"]:
        e["days"].append(LAST)
for f in sorted(glob.glob(os.path.join(HIST, "*-build.json"))):
    d = os.path.basename(f)[:10]
    if BEFORE <= d <= LAST:
        builds[d] = json.load(open(f))["data"]["build"]
for f in sorted(glob.glob(os.path.join(HIST, "*-map.json"))):
    d = os.path.basename(f)[:10]
    if BEFORE <= d <= LAST:
        places[d] = sorted(p["name"] for p in json.load(open(f))["data"]["pois"])
days = sorted(d for d in builds if d >= FIRST)
B = {}
for f in sorted(glob.glob(os.path.join(BR, "shop", "archive", "*.json"))):
    a = json.load(open(f))
    if FIRST <= a["date"] <= LAST:
        for e in a["entries"]:
            if e.get("bundle"):
                B.setdefault(e["bundle"], dict(e, shop_days=[]))["shop_days"].append(a["date"])
bundles = {}
for n in PICKS:
    e = B[n]
    assert FIRST <= e["in"] <= LAST, (n, e["in"])
    bundles[n] = {"in": e["in"], "out": e["out"], "finalPrice": e["final"], "regularPrice": e["regular"], "items": e["items"],
                  "in_todays_shop": LAST in e["shop_days"]}
week = {"note": f"Daily snapshots {BEFORE}..{LAST}: Epic's Battle Royale news tiles ({FIRST}..{LAST}), build and map places "
                f"(sources/history/; {BEFORE} is the day before the week), last weekend's tiles ({PREV[0]}, {PREV[1]}), and the "
                "Item Shop bundles from the saved reset snapshots (shop/archive/). in/out = Epic's in-date and out-date for the listing.",
        "tiles": list(tiles.values()), "last_weekend_tiles": prev_tiles, "builds": builds,
        "place_counts": {d: len(v) for d, v in places.items()}, "bundles": bundles}
json.dump(week, open(os.path.join(HERE, "sources", "week-news.json"), "w"), indent=1, ensure_ascii=False)
man = json.load(open(os.path.join(SRC, "manifest.json")))
fetched = next(f["fetched_utc"] for f in man["files"] if f["file"] == "news.json")
for f in ("build.json", "map.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
files = [f for f in man["files"] if f["file"] in ("build.json", "map.json")]
files.append({"file": "news-1113utc.json", "source": "Epic in-game news feed (Battle Royale MOTDs), this morning's snapshot",
              "url": "https://fortnite-api.com/v2/news", "fetched_utc": fetched})
files.append({"file": "week-news.json", "source": f"News tiles, builds, map places and Item Shop bundles per day {BEFORE}..{LAST}",
              "url": "https://fortnite-api.com/v2/news", "fetched_utc": fetched,
              "note": "fetched_utc is today's snapshot; older days come from the saved daily snapshots (sources/history/, shop/archive/)"})
json.dump({"via": "fortnite-api.com (mirror of Epic's in-game news, build, map and Item Shop)", "files": files},
          open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)

# ---- helpers
os.makedirs(os.path.join(HERE, "img"), exist_ok=True)
phrases, segs, claims = [], [], []
IMG = {}


def ph(text, pause=0.25):
    d = {"text": text, "pause": round(pause + 0.1, 2)}
    s = text
    for k, v in SAY.items():
        s = s.replace(k, v)
    if s != text:
        d["say"] = s
    phrases.append(d)


def day(d):
    n = int(d[-2:])
    m = {"11": "November", "12": "December", "01": "January"}[d[5:7]]
    return f"{m} {n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def art(name):
    """featured (else icon) art of an outfit, looked up by its exact name; returns (rel path, local path)"""
    if name in IMG:
        return IMG[name]
    q = urllib.parse.quote(ART_NAME.get(name, name))
    r = json.load(urllib.request.urlopen(f"https://fortnite-api.com/v2/cosmetics/br/search?name={q}&type=outfit", timeout=60))["data"]
    url = r["images"].get("featured") or r["images"]["icon"]
    p = os.path.join(HERE, "img", r["id"].lower() + ".png")
    if not os.path.exists(p):
        open(p, "wb").write(urllib.request.urlopen(url, timeout=60).read())
        from PIL import Image
        Image.open(p).convert("RGBA").save(p)
    IMG[name] = (f"../../badroyale/video/long/{SLUG}/img/{r['id'].lower()}.png", f"img/{r['id'].lower()}.png")
    return IMG[name]


def outfits(name, k=3):
    return [i[0] for i in bundles[name]["items"] if i[1] == "outfit"][:k]


def names(o):
    return o[0] if len(o) == 1 else ", ".join(o[:-1]) + " and " + o[-1]


def quote(chapter, title, lines, intro):
    body = tiles[title]["body"]
    for ln in lines:
        assert ln.rstrip(".,") in body, (title, ln)
    p0 = len(phrases)
    seg = {"type": "quote", "p": p0, "kicker": "IN-GAME NEWS", "title": title, "lines": [{"p": p0 + 1 + i, "text": ln} for i, ln in enumerate(lines)]}
    if chapter:
        seg["chapter"] = chapter
    segs.append(seg)
    ph(intro, 0.2)
    for ln in lines:
        ph(ln, 0.2)
    claims.append({"text": f"{title} tile, live {tiles[title]['days'][0]}..{tiles[title]['days'][-1]}", "source": "week-news.json",
                   "match": [title] + [ln.rstrip(".,!") for ln in lines]})


def show(name, chapter=None, label=None):
    b = bundles[name]
    o = outfits(name)
    s = {"type": "items", "p": len(phrases), "title": label or name.replace(" Bundle", ""),
         "items": [{"img": art(i)[0], "name": i, "rarity": "epic", "price": None} for i in o]}
    if chapter:
        s["chapter"] = chapter
    segs.append(s)
    claims.append({"text": f"{name}: in {b['in']}, {b['finalPrice']} (listed {b['regularPrice']}), {len(b['items'])} items, out {b['out']}, in today's shop {b['in_todays_shop']}; outfits {o}",
                   "source": "week-news.json", "match": [name, f'"finalPrice": {b["finalPrice"]}', f'"regularPrice": {b["regularPrice"]}', b["out"]] + o})
    return b, o


def ver(d):
    return builds[d].split("Release-")[1].split("-")[0]


# ---- facts checked up front
assert len(days) == 7, days
assert {ver(d) for d in builds} == {"44.10"}, builds
NP = len(places[LAST])
assert all(len(places[d]) == NP for d in places) and NP == 44 and all(places[d] == places[LAST] for d in places)
ERA, INF, HAM, DXP = "A New Era Begins Now", "Win to Become an Infinite", "The Hammer Is Down", "Double XP and Infinite Hours"
DOOM, DRAKE, SNAF = "Stand with Doctor Doom or the Avengers", "Drake Outfits", "Open Four Presents for Snaffle"
DUST, DROP, FROZ = "More Sprite Dust and XP", "Drop Day This Thursday", "Find Frozen Sprite Variants"
NOW = {t["title"] for t in json.load(open(AM))["data"]["br"]["motds"]}
assert {ERA, SNAF, INF, HAM, DXP} == NOW, NOW
for t in (ERA, INF, HAM):
    assert tiles[t]["days"] == days, t
assert tiles[SNAF]["days"] == days[1:], tiles[SNAF]["days"]
assert tiles[DOOM]["days"] == [FIRST] and tiles[DRAKE]["days"] == [FIRST] and tiles[DUST]["days"] == ["2026-12-21"]
assert tiles[DROP]["days"] == ["2026-12-22", "2026-12-23"] and tiles[FROZ]["days"] == ["2026-12-24"]
assert tiles[DXP]["days"] == ["2026-12-25", LAST] and prev_tiles.get(DXP) == list(PREV), prev_tiles.get(DXP)
assert len(tiles) == 10, list(tiles)
for n in PICKS:
    assert len(outfits(n)) >= 1, n

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "FORTNITE THIS WEEK", "lines": ["Winterfest week", f"and {len(PICKS)} collabs"]})
ph(f"A new Outfit to unlock in the Winterfest cabin, a Frozen Drop Day on Christmas Eve, Double XP again today, and {len(PICKS)} collabs in the Item Shop, from Family Guy and Murder Drones to KPop Demon Hunters and Hogwarts.")
ph(f"This is everything that happened in Fortnite from {day(FIRST)} to {day(LAST)}, straight from Epic's in-game news and Item Shop.", 0.25)
ph("Let's get into it!", 0.4)
claims.append({"text": "Hook: Snaffle Outfit from presents, Drop Day Dec 24 with Frozen Sprite variants, Double XP tile today, collabs this week",
               "source": "week-news.json",
               "match": ["to unlock the Snaffle Outfit", "Drop Day arrives this Thursday, December 24", DXP, "Family Guy Bundle",
                         "Murder Drones Bundle", "KPop Demon Hunters Bundle", "Celebration of Hogwarts Bundle"]})

# ---- winterfest
quote("Winterfest", SNAF, ["'Tis the season for Snaffle!", "Open four presents in the Winterfest cabin to unlock the Snaffle Outfit."],
      f"First, Winterfest. Since {day(tiles[SNAF]['days'][0])}, this tile has been up every day.")
ph("So open four presents in the cabin, and the Snaffle Outfit is yours.", 0.3)
quote(None, DROP, ["Drop Day arrives this Thursday, December 24, at 9 AM ET with Frozen Sprite variants!"],
      f"On {day(tiles[DROP]['days'][0])}, Epic announced a Drop Day.")
quote(None, FROZ, ["Get ready for a super chill Drop Day!",
                   "Frozen Sprite variants have arrived, so drop in and track them down before the trail goes cold."],
      f"And on {day(tiles[FROZ]['days'][0])}, Christmas Eve, it happened. Find Frozen Sprite Variants.")
ph("That tile was only up for that one day.", 0.3)

# ---- doom in reload
quote("Doom in Reload", DOOM, ["The showdown between the Avengers and Doctor Doom has begun in Reload!",
                               "Pick a faction, claim faction loot, and explore the X-Mansion, Castle Doom, and Bigtown City."],
      f"Over in Reload, the Marvel event kept going. On {day(FIRST)}, this one went up: Stand with Doctor Doom or the Avengers.")
ph("And Marvel stayed in the shop too: the Hulk Bundle and the Brand New Day Bundle with Spider-Man both landed today.", 0.3)
claims.append({"text": "Hulk Bundle and Brand New Day Bundle in 12-26; Spider-Man (Brand New Day) outfit", "source": "week-news.json",
               "match": ["Hulk Bundle", "Brand New Day Bundle", "Spider-Man (Brand New Day)", f'"in": "{LAST}"']})

# ---- no update
segs.append({"type": "stat", "p": len(phrases), "chapter": "No update", "big": "v44.10", "label": f"still {NP} places on the map"})
ph(f"No new update this week. The game stayed on version 44.10 every day, and the official map still has {NP} places, the same ones as last week.", 0.3)
claims.append({"text": f"Build 44.10 every day {BEFORE}..{LAST}; {NP} places every day, same list", "source": "week-news.json",
               "match": ["Release-44.10", f'"{BEFORE}": {NP}', f'"{LAST}": {NP}']})

# ---- double xp again
quote("Double XP again", DXP,
      ["Earn double XP in Battle Royale, Battle Royale First-Person, and Reload from 9 AM ET Saturday to 9 AM ET Sunday!",
       "Then drop into Infinite Hours in Battle Royale and Battle Royale First-Person, 2-4 PM ET and 9-11 PM ET, with three Shockwaves and boosted rates of Infinite Sprite variants in all chests."],
      "And this weekend, Double XP and Infinite Hours is back. It was up last weekend too, and it went back up yesterday.")
ph("In Central time, double XP runs from 8 AM today to 8 AM tomorrow, and Infinite Hours are 1 to 3 PM and 8 to 10 PM, so the evening round is still ahead.", 0.4)
claims.append({"text": f"DXP tile {PREV} and 12-25..12-26; 9 AM ET = 8 AM CT; 2-4 PM ET = 1-3 PM CT; 9-11 PM ET = 8-10 PM CT",
               "source": "week-news.json", "match": ['"last_weekend_tiles"', "from 9 AM ET Saturday to 9 AM ET Sunday", "2-4 PM ET and 9-11 PM ET"]})

# ---- tiles that came and went
segs.append({"type": "stat", "p": len(phrases), "chapter": "News in and out", "big": str(len(tiles)), "label": "news tiles this week"})
ph(f"{len(tiles)} different news tiles were up at some point this week. Two more came and went.", 0.25)
claims.append({"text": f"{len(tiles)} tiles this week", "source": "week-news.json", "match": list(tiles)})
ph(f"Drake Outfits was up on {day(FIRST)}: the Drizzy, The Boy, or the Drake Outfit, each with customizable Style options.", 0.2)
ph(f"More Sprite Dust and XP was up for one day, {day('2026-12-21')}: double Sprite Dust and XP, plus more Sprite Chests.", 0.2)
ph("And three tiles stayed up all week: A New Era Begins Now, Win to Become an Infinite, and The Hammer Is Down, so Mjolnir is still out there.", 0.3)
claims.append({"text": "Drake Outfits only 12-20; More Sprite Dust and XP only 12-21; 3 tiles all week", "source": "week-news.json",
               "match": [DRAKE, "the Drizzy, The Boy, or the Drake Outfit, each with customizable Style options", DUST,
                         "double Sprite Dust and XP, plus more Sprite Chests", ERA, INF, HAM, "Mjolnir is unlocked"]})

# ---- collabs, day by day
segs.append({"type": "stat", "p": len(phrases), "chapter": "The shop", "big": str(len(PICKS)), "label": "collab bundles this week"})
ph(f"Now the Item Shop. {len(PICKS)} collab bundles went live this week. Here they are, day by day, with every price.", 0.3)
claims.append({"text": f"{len(PICKS)} picked collab bundles with an in-date {FIRST}..{LAST}", "source": "week-news.json", "match": PICKS})
seen_day = set()
code_done = False
for n in sorted(PICKS, key=lambda x: (bundles[x]["in"], PICKS.index(x))):
    d = bundles[n]["in"]
    b, o = show(n, chapter=day(d) if d not in seen_day else None)
    lead = f"On {day(d)}," if d not in seen_day else "Same day,"
    seen_day.add(d)
    short = n.replace(" Bundle", "")
    still = f"still in the shop until {day(b['out'])}" if b["out"] > LAST else ("in the shop until today" if b["out"] == LAST else f"gone after {day(b['out'])}")
    o = [x.split(" (")[0] for x in o]
    ph(f"{lead} {'' if short.startswith('The ') else 'the '}{short} Bundle." if o == [short] or all(x in short for x in o) else f"{lead} {short}, with {names(o)}.", 0.15)
    ph(f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}, with {len(b['items'])} items. It's {still}." if b["out"] >= LAST else
       f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}, with {len(b['items'])} items. It was in the shop until {day(b['out'])}.", 0.25)
    if not code_done and d >= "2026-12-23":
        segs.append({"type": "code", "p": len(phrases)})
        ph("Quick one: if you're grabbing anything from the Item Shop this week, use code BAD. It really helps the channel.", 0.4)
        code_done = True

# ---- by the numbers
segs.append({"type": "title", "p": len(phrases), "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["The week's collabs", "by the numbers"]})
ph("A few numbers from all of that.", 0.25)
top = max(PICKS, key=lambda n: bundles[n]["finalPrice"])
tops = [n for n in PICKS if bundles[n]["finalPrice"] == bundles[top]["finalPrice"]]
low = min(PICKS, key=lambda n: bundles[n]["finalPrice"])
lows = [n for n in PICKS if bundles[n]["finalPrice"] == bundles[low]["finalPrice"]]
g = max(bundles[n]["regularPrice"] - bundles[n]["finalPrice"] for n in PICKS)
gaps = [n for n in PICKS if bundles[n]["regularPrice"] - bundles[n]["finalPrice"] == g]
most = max(len(bundles[n]["items"]) for n in PICKS)
mostn = [n for n in PICKS if len(bundles[n]["items"]) == most]
busiest = Counter(bundles[n]["in"] for n in PICKS).most_common()
bc = busiest[0][1]
bds = sorted(d for d, c in busiest if c == bc)
j = lambda ns: " and the ".join(ns)
ph(f"The priciest: the {j(tops)}, at {bundles[top]['finalPrice']:,} V-Bucks.", 0.2)
ph(f"The lowest: the {j(lows)}, at {bundles[low]['finalPrice']:,}.", 0.2)
ph(f"The biggest gap between the listed price and the real price: the {j(gaps)}, {g:,} V-Bucks apart.", 0.2)
ph(f"The most items in one bundle: {most}, in the {j(mostn)}.", 0.2)
ph(f"And the busiest day was {day(bds[0])}, with {bc} of these collabs landing at once." if len(bds) == 1 else
   f"And the busiest days were " + " and ".join(day(d) for d in bds) + f", with {bc} of these collabs landing on each.", 0.3)
claims.append({"text": f"Priciest {tops}, lowest {lows}, biggest gap {gaps} ({g}), most items {most} in {mostn}, busiest {bds} ({bc} each)",
               "source": "week-news.json", "match": tops + lows + gaps + mostn + [f'"in": "{d}"' for d in bds]})

# ---- recap
still_now = [n for n in PICKS if bundles[n]["out"] > LAST]
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Winterfest week", f"{len(PICKS)} collabs"]})
ph(f"Quick recap. Snaffle from four presents, Frozen Sprites on Drop Day, Doctor Doom against the Avengers in Reload, no update, Double XP and Infinite Hours today, and {len(PICKS)} collabs in the shop.", 0.2)
sn = [n.replace(" Bundle", "") for n in still_now]
ph("Still in the shop after today: " + ", ".join(sn[:-1]) + f" and {sn[-1]}.", 0.25)
claims.append({"text": f"Out after {LAST}: {still_now}", "source": "week-news.json", "match": still_now})
ph("Which collab was your favorite this week? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

json.dump({"title": f"Fortnite This Week: Winterfest and {len(PICKS)} Collabs", "map": "blank",
           "caption": "#EpicPartner Everything that happened in Fortnite this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteNews",
           "claims": claims, "segments": segs}, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = "Fortnite This Week ❄️ Free Snaffle, Frozen Drop Day, Family Guy, KPop Demon Hunters & Hogwarts (Dec 20 - Dec 26)"
if len(yt) > 100:
    yt = "Fortnite This Week ❄️ Snaffle, Drop Day, KPop Demon Hunters & Hogwarts (Dec 20 - Dec 26)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that happened in Fortnite this week ❄️ the Snaffle Outfit from four presents in the Winterfest cabin, "
                      "Drop Day on December 24 with Frozen Sprite variants, Doctor Doom vs the Avengers in Reload, no update this week "
                      f"(still v44.10, {NP} places on the map), Double XP and Infinite Hours again this Saturday, the news tiles that came and went, "
                      f"and {len(PICKS)} collabs in the Item Shop: " + ", ".join(n.replace(' Bundle', '') for n in PICKS) +
                      ", with every price and which ones are still in the shop. Straight from Epic's in-game news and Item Shop.\n\n"
                      "Which collab was your favorite? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteNews #FortniteItemShop",
           "tags": ["fortnite", "fortnite news", "fortnite this week", "fortnite winterfest", "fortnite snaffle", "fortnite drop day",
                    "fortnite collabs", "fortnite item shop", "fortnite kpop demon hunters", "fortnite hogwarts"],
           "thumb": {"lines": ["THIS WEEK"], "big": "HOGWARTS", "chip": f"+{len(PICKS)} SHOP COLLABS",
                     "chars": [art("Rumi (HUNTR/X)")[1], art("Audacious Adventurer")[1]]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

"""Generate the "Fortnite This Week" long video (Dec 27 - Jan 2) from the saved daily sources.

    python3 make_week_news.py      (writes long.json, vo.json, post.json, sources/, img/ next to this file)

News: Winterfest kept going (Snaffle from four presents), the Marvel tiles wound down (The Hammer Is Down gone after
Dec 30, Doom vs the Avengers gone after Dec 31, the Doctor Doom Outfit back in the shop), More Sprite Dust and XP for
one day, Infinite Hours this Saturday, A Very Kim Holiday new today, and no update (same build, same 44 places). Every
tile quoted word for word. Shop: the collab bundles that went live this week, with prices, from the Item Shop archive
(shop/archive/<day>.json). All folded into sources/week-news.json. Outfit art from fortnite-api.com cosmetics search
(pictures only, no facts).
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
FIRST, LAST, BEFORE = "2026-12-27", "2027-01-02", "2026-12-26"
PICKS = ["KINGDOM HEARTS Bundle", "Madison Beer Bundle", "Lord of the Rings Bundle", "Deadpool & Wolverine Bundle",
         "Raccoon City Survivors Bundle", "S.T.A.R.S. Team Bundle", "Doom Bundle", "Scarlet Witch Bundle",
         "Batman Beyond Bundle", "Lola Bunny & Daffy Duck Bundle", "Playboi Carti Bundle", "Buzz Lightyear & Emperor Zurg Bundle",
         "Five Nights at Freddy's Bundle", "Hazbin Hotel Bundle", "Anakin Skywalker Bundle", "Darth Maul Bundle",
         "Padmé Amidala Bundle"]
SAY = {" & ": " and ", "v44.10": "version 44 point 10", "44.10": "44 point 10", "’": "'", "KINGDOM HEARTS": "Kingdom Hearts",
       "S.T.A.R.S.": "Stars", "2-4 PM ET and 9-11 PM ET": "2 to 4 PM and 9 to 11 PM Eastern", "Padmé": "Padme",
       "(Pen & Ink)": "pen and ink", "Kim K": "Kim K"}
ART_NAME = {}

# ---- week file
tiles, builds, places = {}, {}, {}
for f in sorted(glob.glob(os.path.join(HIST, "*-news.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d <= LAST:
        for t in json.load(open(f))["data"]["br"]["motds"]:
            tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})["days"].append(d)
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
week = {"note": f"Daily snapshots {BEFORE}..{LAST}: Epic's Battle Royale news tiles ({FIRST}..{LAST}, one snapshot a day; "
                f"{LAST} is today's 11:14 UTC fetch), build and map places (sources/history/; {BEFORE} is the day before the week), "
                "and the Item Shop bundles from the saved reset snapshots (shop/archive/). in/out = Epic's in-date and out-date for the listing.",
        "tiles": list(tiles.values()), "builds": builds,
        "place_counts": {d: len(v) for d, v in places.items()}, "bundles": bundles}
json.dump(week, open(os.path.join(HERE, "sources", "week-news.json"), "w"), indent=1, ensure_ascii=False)
man = json.load(open(os.path.join(SRC, "manifest.json")))
fetched = next(f["fetched_utc"] for f in man["files"] if f["file"] == "news.json")
for f in ("build.json", "map.json", "news.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
files = [f for f in man["files"] if f["file"] in ("build.json", "map.json", "news.json")]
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
ERA, INF, HAM, SNAF = "A New Era Begins Now", "Win to Become an Infinite", "The Hammer Is Down", "Open Four Presents for Snaffle"
DOOM, DOOMO, DUST = "Stand with Doctor Doom or the Avengers", "Doctor Doom Outfit", "More Sprite Dust and XP"
IH, KIM = "Infinite Hours This Saturday", "A Very Kim Holiday"
for t in (ERA, INF, SNAF):
    assert tiles[t]["days"] == days, t
assert tiles[HAM]["days"][-1] == "2026-12-30" and tiles[HAM]["days"][0] == FIRST
assert tiles[DOOM]["days"][0] == FIRST and tiles[DOOM]["days"][-1] == "2026-12-31"
assert tiles[DOOMO]["days"] == ["2026-12-31", "2027-01-01"] and tiles[DUST]["days"] == ["2026-12-28"]
assert tiles[IH]["days"] == ["2027-01-01", LAST] and tiles[KIM]["days"] == [LAST]
assert len(tiles) == 9, list(tiles)
NOW = {t for t in tiles if LAST in tiles[t]["days"]}
assert NOW == {ERA, INF, SNAF, IH, KIM}, NOW
assert bundles["Doom Bundle"]["in"] == "2026-12-29"
for n in PICKS:
    assert len(outfits(n)) >= 1, n

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "FORTNITE THIS WEEK", "lines": ["Infinite Hours today", f"and {len(PICKS)} collabs"]})
ph(f"Infinite Hours are on today, the Marvel news tiles wound down, and {len(PICKS)} collabs hit the Item Shop, from Five Nights at Freddy's and Hazbin Hotel to Batman Beyond and three Star Wars bundles.")
ph(f"This is everything that happened in Fortnite from {day(FIRST)} to {day(LAST)}, straight from Epic's in-game news and Item Shop.", 0.25)
ph("Let's get into it!", 0.4)
claims.append({"text": "Hook: Infinite Hours this Saturday; Marvel tiles gone; collabs this week", "source": "week-news.json",
               "match": [IH, HAM, DOOM, "Five Nights at Freddy's Bundle", "Hazbin Hotel Bundle", "Batman Beyond Bundle",
                         "Anakin Skywalker Bundle", "Darth Maul Bundle", "Padmé Amidala Bundle"]})

# ---- infinite hours
quote("Infinite Hours", IH,
      ["Infinite Hours arrive this Saturday, 2-4 PM ET and 9-11 PM ET, in Battle Royale and Battle Royale First-Person!",
       "Drop in with three Shockwaves and find boosted rates of Frozen Sprite variants in all chests."],
      f"First, the big one for today. On {day(tiles[IH]['days'][0])}, this tile went up: Infinite Hours This Saturday.")
ph("That Saturday is today, January 2nd.", 0.3)

# ---- winterfest
quote("Winterfest", SNAF, ["'Tis the season for Snaffle!", "Open four presents in the Winterfest cabin to unlock the Snaffle Outfit."],
      "Winterfest is still going. This tile was up every single day this week.")
ph("So if you haven't yet, open four presents in the cabin and the Snaffle Outfit is yours.", 0.3)

# ---- marvel
quote("Marvel wraps up", HAM, ["Wield the power of Thor!", "Mjolnir is unlocked and waiting on the Continent."],
      f"Now Marvel. The Hammer Is Down was up from {day(FIRST)} to {day(tiles[HAM]['days'][-1])}.")
ph(f"After {day(tiles[HAM]['days'][-1])}, that tile was gone from the in-game news.", 0.25)
quote(None, DOOM, ["The showdown between the Avengers and Doctor Doom has begun in Reload!"],
      f"The Doctor Doom versus the Avengers tile for Reload showed up for the last time on {day(tiles[DOOM]['days'][-1])}.")
quote(None, DOOMO, ["None shall stand above Doom!", "The Doctor Doom Outfit is back in the Item Shop."],
      f"And on {day(tiles[DOOMO]['days'][0])} and {day(tiles[DOOMO]['days'][1])}, this one: Doctor Doom Outfit.")
b = bundles["Doom Bundle"]
ph(f"The Doom Bundle went live on {day(b['in'])}: {b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}, with {len(b['items'])} items, until {day(b['out'])}.", 0.3)
claims.append({"text": f"Doom Bundle in {b['in']} out {b['out']}, {b['finalPrice']} (listed {b['regularPrice']}), {len(b['items'])} items",
               "source": "week-news.json", "match": ["Doom Bundle", f'"finalPrice": {b["finalPrice"]}', f'"regularPrice": {b["regularPrice"]}', b["out"]]})

# ---- other tiles
quote("New today", KIM, ["Holiday style, upgraded!"], f"Brand new today: A Very Kim Holiday.")
ph("It's all about the Holiday Kim K Outfit, the Selfie Control Emote and the Kim's Cozy Tote Pickaxe.", 0.3)
claims.append({"text": "A Very Kim Holiday names the Holiday Kim K Outfit, Selfie Control Emote, Kim’s Cozy Tote Pickaxe", "source": "week-news.json",
               "match": [KIM, "Holiday Kim K Outfit", "Selfie Control Emote", "Kim’s Cozy Tote Pickaxe"]})
segs.append({"type": "stat", "p": len(phrases), "chapter": "News in and out", "big": str(len(tiles)), "label": "news tiles this week"})
ph(f"{len(tiles)} different news tiles were up at some point this week.", 0.2)
ph(f"More Sprite Dust and XP was up for one day, {day(tiles[DUST]['days'][0])}: double Sprite Dust and XP, plus more Sprite Chests.", 0.2)
ph("And two more stayed up all week: A New Era Begins Now and Win to Become an Infinite.", 0.3)
claims.append({"text": f"{len(tiles)} tiles this week; Sprite Dust only 12-28; Era and Infinite all week", "source": "week-news.json",
               "match": list(tiles) + ["double Sprite Dust and XP, plus more Sprite Chests"]})

# ---- no update
segs.append({"type": "stat", "p": len(phrases), "chapter": "No update", "big": "v44.10", "label": f"still {NP} places on the map"})
ph(f"No new update this week either. The game stayed on version 44.10 every day, and the official map still has {NP} places, the same ones as last week.", 0.3)
claims.append({"text": f"Build 44.10 every day {BEFORE}..{LAST}; {NP} places every day, same list", "source": "week-news.json",
               "match": ["Release-44.10", f'"{BEFORE}": {NP}', f'"{LAST}": {NP}']})

# ---- collabs, day by day
SHOPS = [n for n in PICKS if n != "Doom Bundle"]
segs.append({"type": "stat", "p": len(phrases), "chapter": "The shop", "big": str(len(PICKS)), "label": "collab bundles this week"})
ph(f"Now the Item Shop. {len(PICKS)} collab bundles went live this week, Doom included. Here are the rest, day by day, with every price.", 0.3)
claims.append({"text": f"{len(PICKS)} picked collab bundles with an in-date {FIRST}..{LAST}", "source": "week-news.json", "match": PICKS})
seen_day = set()
code_done = False
for n in sorted(SHOPS, key=lambda x: (bundles[x]["in"], PICKS.index(x))):
    d = bundles[n]["in"]
    b, o = show(n, chapter=day(d) if d not in seen_day else None)
    lead = f"On {day(d)}," if d not in seen_day else "Same day,"
    seen_day.add(d)
    short = n.replace(" Bundle", "")
    still = f"still in the shop until {day(b['out'])}" if b["out"] > LAST else "in the shop until today"
    o = [x.split(" (")[0] for x in o]
    ph(f"{lead} the {short} Bundle." if o == [short] or all(x in short for x in o) else f"{lead} {short}, with {names(o)}.", 0.15)
    ph(f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}, with {len(b['items'])} items. It's {still}." if b["out"] >= LAST else
       f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}, with {len(b['items'])} items. It was in the shop until {day(b['out'])}.", 0.25)
    if not code_done and d >= "2026-12-30":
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
j = lambda ns: ns[0] if len(ns) == 1 else ", the ".join(ns[:-1]) + " and the " + ns[-1]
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
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Infinite Hours today", f"{len(PICKS)} collabs"]})
ph(f"Quick recap. Infinite Hours today, Snaffle still unlockable from four presents, the Marvel tiles gone, A Very Kim Holiday new today, no update, and {len(PICKS)} collabs in the shop.", 0.2)
sn = [n.replace(" Bundle", "") for n in still_now]
ph("Still in the shop after today: " + ", ".join(sn[:-1]) + f" and {sn[-1]}.", 0.25)
claims.append({"text": f"Out after {LAST}: {still_now}", "source": "week-news.json", "match": still_now})
ph("Which collab was your favorite this week? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

json.dump({"title": f"Fortnite This Week: Infinite Hours and {len(PICKS)} Collabs", "map": "blank",
           "caption": "#EpicPartner Everything that happened in Fortnite this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteNews",
           "claims": claims, "segments": segs}, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = "Fortnite This Week 🎆 Five Nights at Freddy's, Hazbin Hotel & Star Wars (Dec 27 - Jan 2)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that happened in Fortnite this week 🎆 Infinite Hours this Saturday, the Snaffle Outfit still unlockable from four presents, "
                      "the Marvel tiles winding down (The Hammer Is Down and Doom vs the Avengers gone, the Doctor Doom Outfit back in the shop), "
                      f"A Very Kim Holiday, no update this week (still v44.10, {NP} places on the map), "
                      f"and {len(PICKS)} collabs in the Item Shop: " + ", ".join(n.replace(' Bundle', '') for n in PICKS) +
                      ", with every price and which ones are still in the shop. Straight from Epic's in-game news and Item Shop.\n\n"
                      "Which collab was your favorite? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteNews #FortniteItemShop",
           "tags": ["fortnite", "fortnite news", "fortnite this week", "fortnite infinite hours", "fortnite five nights at freddys",
                    "fortnite hazbin hotel", "fortnite star wars", "fortnite collabs", "fortnite item shop", "fortnite batman beyond"],
           "thumb": {"lines": ["THIS WEEK"], "big": "FREDDY'S", "chip": f"+{len(PICKS)} SHOP COLLABS",
                     "chars": [art("Freddy Fazbear")[1], art("Alastor")[1]]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

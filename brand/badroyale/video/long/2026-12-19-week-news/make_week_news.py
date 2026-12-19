"""Generate the "Fortnite This Week" long video (Dec 13 - Dec 19) from the saved daily sources.

    python3 make_week_news.py      (writes long.json, vo.json, post.json, sources/, img/ next to this file)

News: Winterfest arrived (Dec 17), Marvel's Doomsday event came to Reload (Dec 17), v44.10 on Dec 18 with two new map
places (Crackshot's Cabin and another Infinity Vault), Double XP and Infinite Hours this Saturday, and the tiles that
came and went (Hotline Bling Emote, More Sprite Dust and XP, Drake Outfits). Every tile quoted word for word. Shop: the
collab bundles that went live this week, with prices, from the Item Shop archive (shop/archive/<day>.json). All folded
into sources/week-news.json. Outfit art from fortnite-api.com cosmetics search (pictures only, no facts).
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
FIRST, LAST, BEFORE = "2026-12-13", "2026-12-19", "2026-12-12"
PICKS = ["Kung Fu Panda Bundle", "Bart & Lisa Simpson Bundle", "Tighty Whities Homer & Plopper Bundle", "Cleveland Brown Bundle",
         "Typical Gamer Bundle", "Loserfruit Bundle",
         "Ant-Man Bundle", "Loki Bundle", "Thunderbolts Bundle", "Bikini Bottom Ice Spice & Patrick Star Bundle",
         "David Beckham Bundle",
         "MrBeast Bundle", "MrBeast6000 Bundle",
         "Avengers: Doomsday Bundle",
         "Dune: Part Three Bundle", "Snow Miku Bundle"]
SAY = {" & ": " and ", "v44.10": "version 44 point 10", "44.10": "44 point 10", "44.00": "44", "’": "'",
       "2-4 PM ET and 9-11 PM ET": "2 to 4 PM and 9 to 11 PM Eastern", "MrBeast6000": "Mr Beast 6000", "MrBeast": "Mr Beast",
       "Ant-Man": "Ant Man", "Loserfruit": "Loser fruit", "X-Mansion": "X Mansion", "Avengers: Doomsday": "Avengers Doomsday",
       "Dune: Part Three": "Dune Part Three", "Dune 3": "Dune 3", "9 AM ET": "9 AM Eastern"}

# ---- week file
tiles, builds, places = {}, {}, {}
for f in sorted(glob.glob(os.path.join(HIST, "*-news.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d < LAST:
        for t in json.load(open(f))["data"]["br"]["motds"]:
            tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})["days"].append(d)
AM = os.path.join(HERE, "sources", "news-1113utc.json")   # today's 11:14 UTC snapshot (the 15:41 UTC fetch may replace history)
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
added = {}
for a, b in zip(sorted(places)[:-1], sorted(places)[1:]):
    plus = Counter(places[b]) - Counter(places[a])
    if plus:
        added[b] = sorted(plus.elements())
week = {"note": f"Daily snapshots {BEFORE}..{LAST}: Epic's Battle Royale news tiles ({FIRST}..{LAST}), build and map places "
                f"(sources/history/; {BEFORE} is the day before the week, for the change), and the Item Shop bundles from the saved "
                "reset snapshots (shop/archive/). in/out = Epic's in-date and out-date for the listing.",
        "tiles": list(tiles.values()), "builds": builds, "place_counts": {d: len(v) for d, v in places.items()},
        "places_added": added, "bundles": bundles}
json.dump(week, open(os.path.join(HERE, "sources", "week-news.json"), "w"), indent=1, ensure_ascii=False)
man = json.load(open(os.path.join(SRC, "manifest.json")))
fetched = next(f["fetched_utc"] for f in man["files"] if f["file"] == "news.json")
for f in ("news.json", "build.json", "map.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
files = [f for f in man["files"] if f["file"] in ("news.json", "build.json", "map.json")]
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
    q = urllib.parse.quote(name)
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
UPD = "2026-12-18"
assert {ver(d) for d in days if d < UPD} == {"44.00"} and {ver(d) for d in days if d >= UPD} == {"44.10"}, builds
assert ver(BEFORE) == "44.00"
OP, NP = len(places[BEFORE]), len(places[LAST])
assert (OP, NP) == (42, 44) and added == {UPD: ["Crackshot's Cabin", "Infinity Vault"]}, (OP, NP, added)
assert all(len(places[d]) == OP for d in days if d < UPD) and all(len(places[d]) == NP for d in days if d >= UPD)
VAULTS_OLD, VAULTS_NEW = places[BEFORE].count("Infinity Vault"), places[LAST].count("Infinity Vault")
assert (VAULTS_OLD, VAULTS_NEW) == (6, 7), (VAULTS_OLD, VAULTS_NEW)
ERA, INF, HAM, DXP = "A New Era Begins Now", "Win to Become an Infinite", "The Hammer Is Down", "Double XP and Infinite Hours"
DOOM, MASK, ICON = "Doomsday Arrives December 17", "The Mask is Off", "Conquer Iconic Ground"
WB, WR, CAB = "Winterfest Begins December 17", "Winterfest Returns December 17", "The Cabin Is Open, Gifts Await"
NOW = {t["title"] for t in json.load(open(AM))["data"]["br"]["motds"]}
assert {ERA, INF, HAM, DXP, "Drake Outfits"} == NOW, NOW
for t in (ERA, INF, HAM):
    assert tiles[t]["days"] == days, t
assert tiles[DXP]["days"] == [UPD, LAST]
assert tiles[DOOM]["days"] == ["2026-12-14"] and tiles[MASK]["days"] == ["2026-12-15", "2026-12-16"]
assert tiles[ICON]["days"] == ["2026-12-17", "2026-12-18"]
assert tiles[WB]["days"] == ["2026-12-15"] and tiles[WR]["days"] == ["2026-12-16"] and tiles[CAB]["days"] == ["2026-12-17"]
assert tiles["Hotline Bling Emote"]["days"] == [FIRST] and tiles["More Sprite Dust and XP"]["days"] == ["2026-12-14"]
assert tiles["Drake Outfits"]["days"] == [FIRST, LAST]
for n in PICKS:
    assert len(outfits(n)) >= 1, n

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "FORTNITE THIS WEEK", "lines": ["Winterfest and Doomsday", f"and {len(PICKS)} collabs"]})
ph(f"Winterfest is here, Doctor Doom took over Reload, a new update added two places to the map, and {len(PICKS)} collabs hit the Item Shop, from Kung Fu Panda and Ice Spice to MrBeast and Dune.")
ph(f"This is everything that happened in Fortnite from {day(FIRST)} to {day(LAST)}, straight from Epic's in-game news and Item Shop.", 0.25)
ph("Let's get into it!", 0.4)
claims.append({"text": "Hook: Winterfest, Doom in Reload, update with two new places, collabs that went live this week", "source": "week-news.json",
               "match": ["Winterfest kicks off December 17", "Doctor Doom’s forces are battling for control of Reload", "Kung Fu Panda Bundle",
                         "Bikini Bottom Ice Spice & Patrick Star Bundle", "MrBeast Bundle", "Dune: Part Three Bundle", '"places_added"']})

# ---- winterfest
quote("Winterfest", WB, ["Deck the halls with spirited Sprites!", "Winterfest kicks off December 17 with gifts to unwrap through January 8."],
      f"First, Winterfest. On {day(tiles[WB]['days'][0])}, Epic announced it.")
quote(None, CAB, ["Join the Sprites for holiday havoc in the cabin!", "Open presents throughout Winterfest to unlock frosty rewards, including two Outfits."],
      f"And on {day(tiles[CAB]['days'][0])}, it started. The Cabin Is Open, Gifts Await.")
ph("So there are presents to open in the cabin until January 8th, and two of the rewards are Outfits.", 0.3)

# ---- doomsday
quote("Doomsday in Reload", DOOM, ["Marvel's heroes and villains clash in Reload on December 17!",
                                   "Join the mighty Avengers or side with the sinister Doctor Doom to earn unique faction loot."],
      f"Next, Marvel. On {day(tiles[DOOM]['days'][0])}, this tile went up: Doomsday Arrives December 17.")
quote(None, ICON, ["Marvel’s heroes and Doctor Doom’s forces are battling for control of Reload!",
                   "Discover and fight through a mix of classic and brand-new locations, including Castle Doom, the X-Mansion, and Bigtown City."],
      f"And on {day(tiles[ICON]['days'][0])}, it arrived. Conquer Iconic Ground.")
ph(f"The Avengers: Doomsday Bundle hit the shop the next day, with Doctor Doom and Cyclops. More on that in a minute.", 0.3)
claims.append({"text": "Avengers: Doomsday Bundle in 12-18 with Doctor Doom and Cyclops outfits", "source": "week-news.json",
               "match": ["Avengers: Doomsday Bundle", "Doctor Doom (Avengers: Doomsday)", "Cyclops (Avengers: Doomsday)", '"in": "2026-12-18"']})

# ---- update
segs.append({"type": "stat", "p": len(phrases), "chapter": "The update", "big": "v44.10", "label": f"{NP} places on the map"})
ph(f"On {day(UPD)}, the game updated from version 44.00 to version 44.10, and the official map went from {OP} places to {NP}.", 0.2)
ph(f"The two new ones: Crackshot's Cabin, and one more Infinity Vault. That's {VAULTS_NEW} Infinity Vaults now, up from {VAULTS_OLD}.", 0.2)
claims.append({"text": f"Build 44.00 {FIRST}..12-17, 44.10 from {UPD}; places {OP} -> {NP}: +Crackshot's Cabin, +Infinity Vault ({VAULTS_OLD} -> {VAULTS_NEW})",
               "source": "week-news.json", "match": ["Release-44.00", "Release-44.10", f'"{BEFORE}": {OP}', f'"{LAST}": {NP}', "Crackshot's Cabin", "Infinity Vault"]})

# ---- this weekend
quote("Double XP today", DXP,
      ["Earn double XP in Battle Royale, Battle Royale First-Person, and Reload from 9 AM ET Saturday to 9 AM ET Sunday!",
       "Then drop into Infinite Hours in Battle Royale and Battle Royale First-Person, 2-4 PM ET and 9-11 PM ET, with three Shockwaves and boosted rates of Infinite Sprite variants in all chests."],
      "And this weekend: Double XP and Infinite Hours. That's today.")
ph("In Central time, double XP runs from 8 AM today to 8 AM tomorrow, and Infinite Hours are 1 to 3 PM and 8 to 10 PM, so the evening round is still ahead.", 0.4)
claims.append({"text": "9 AM ET = 8 AM CT; 2-4 PM ET = 1-3 PM CT; 9-11 PM ET = 8-10 PM CT", "source": "week-news.json",
               "match": ["from 9 AM ET Saturday to 9 AM ET Sunday", "2-4 PM ET and 9-11 PM ET"]})

# ---- tiles that came and went
segs.append({"type": "stat", "p": len(phrases), "chapter": "News in and out", "big": str(len(tiles)), "label": "news tiles this week"})
ph(f"{len(tiles)} different news tiles were up at some point this week. A few more came and went.", 0.25)
claims.append({"text": f"{len(tiles)} tiles this week", "source": "week-news.json", "match": list(tiles)})
ph(f"The Hotline Bling Emote tile was up for just one day, {day(FIRST)}, and all it said was: It can only mean one thing.", 0.2)
ph(f"Drake Outfits was up on {day(FIRST)}, and it's back again today.", 0.2)
ph(f"More Sprite Dust and XP was up for one day, {day('2026-12-14')}: double Sprite Dust and XP, plus more Sprite Chests.", 0.2)
ph(f"And three tiles stayed up all week: A New Era Begins Now, Win to Become an Infinite, and The Hammer Is Down, so Mjolnir is still out there.", 0.3)
claims.append({"text": "Hotline Bling Emote only 12-13; Drake Outfits 12-13 and 12-19; More Sprite Dust and XP only 12-14; 3 tiles all week",
               "source": "week-news.json",
               "match": ["Hotline Bling Emote", "It can only mean one thing", "Drake Outfits", "More Sprite Dust and XP",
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
    o = [x.split(" (")[0] if " (" in x and x.split(" (")[1].rstrip(")") in short else x for x in o]
    ph(f"{lead} {'' if short.startswith('The ') else 'the '}{short} Bundle." if o == [short] or all(x in short for x in o) else f"{lead} {short}, with {names(o)}.", 0.15)
    ph(f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It's {still}." if b["out"] >= LAST else
       f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It was in the shop until {day(b['out'])}.", 0.25)
    if not code_done and d >= "2026-12-16":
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
j = lambda ns: " and the ".join(ns)
ph(f"The priciest: the {j(tops)}, at {bundles[top]['finalPrice']:,} V-Bucks.", 0.2)
ph(f"The lowest: the {j(lows)}, at {bundles[low]['finalPrice']:,}.", 0.2)
ph(f"The biggest gap between the listed price and the real price: the {j(gaps)}, {g:,} V-Bucks apart.", 0.2)
ph(f"And the most items in one bundle: {most}, in the {j(mostn)}.", 0.3)
claims.append({"text": f"Priciest {tops}, lowest {lows}, biggest gap {gaps} ({g}), most items {most} in {mostn}", "source": "week-news.json",
               "match": tops + lows + gaps + mostn})

# ---- recap
still_now = [n for n in PICKS if bundles[n]["out"] > LAST]
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Winterfest and Doomsday", f"{len(PICKS)} collabs"]})
ph(f"Quick recap. Winterfest and the cabin, Doctor Doom in Reload, version 44.10 with {NP} places, Double XP and Infinite Hours today, and {len(PICKS)} collabs in the shop.", 0.2)
sn = [n.replace(" Bundle", "") for n in still_now]
ph("Still in the shop after today: " + ", ".join(sn[:-1]) + f" and {sn[-1]}.", 0.25)
claims.append({"text": f"Out after {LAST}: {still_now}", "source": "week-news.json", "match": still_now})
ph("Which collab was your favorite this week? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

json.dump({"title": f"Fortnite This Week: Winterfest, Doomsday and {len(PICKS)} Collabs", "map": "blank",
           "caption": "#EpicPartner Everything that happened in Fortnite this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteNews",
           "claims": claims, "segments": segs}, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = "Fortnite This Week ❄️ Winterfest, Doctor Doom, Kung Fu Panda, MrBeast & Dune (Dec 13 - Dec 19)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that happened in Fortnite this week ❄️ Winterfest and the cabin full of presents, "
                      "Doctor Doom and the Avengers battling for Reload, the v44.10 update with Crackshot's Cabin and another Infinity Vault "
                      f"({NP} places on the map), Double XP and Infinite Hours this Saturday, the news tiles that came and went, "
                      f"and {len(PICKS)} collabs in the Item Shop: " + ", ".join(n.replace(' Bundle', '') for n in PICKS) +
                      ", with every price and which ones are still in the shop. Straight from Epic's in-game news and Item Shop.\n\n"
                      "Which collab was your favorite? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteNews #FortniteItemShop",
           "tags": ["fortnite", "fortnite news", "fortnite this week", "fortnite winterfest", "fortnite doctor doom", "fortnite reload",
                    "fortnite collabs", "fortnite item shop", "fortnite mrbeast", "fortnite dune"],
           "thumb": {"lines": ["THIS WEEK"], "big": "DOOMSDAY", "chip": f"+{len(PICKS)} SHOP COLLABS",
                     "chars": [art("Doctor Doom (Avengers: Doomsday)")[1], art("Chani (Dune 3)")[1]]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

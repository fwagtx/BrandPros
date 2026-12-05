"""Generate the "Fortnite This Week" long video (Nov 29 - Dec 5) from the saved daily sources.

    python3 make_week_news.py      (writes long.json, vo.json, post.json, sources/, img/ next to this file)

News: the Chapter 7 finale week. The Chapter End Event, Final Treasure Hours and A New Era Begins tiles, quoted word
for word; the tiles that came and went (Unvaulted Loot Ahoy, the Straw Hats outfits, Devil Fruits, A$AP Rocky).
Game: v43.11 and the same 16 places all week. Shop: the collab bundles that went live this week, with prices, from
the Item Shop archive (shop/archive/<day>.json). All folded into sources/week-news.json. Outfit art from
fortnite-api.com cosmetics search (pictures only, no facts).
"""
import glob
import json
import os
import shutil
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
BR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(BR, "sources")
HIST = os.path.join(SRC, "history")
FIRST, LAST = "2026-11-29", "2026-12-05"
PICKS = ["Scott Pilgrim Bundle", "Liv Morgan Bundle", "Undertaker & Cody Rhodes Bundle", "Stone Cold Steve Austin Bundle",
         "Black Clover Bundle",
         "Ali-A Bundle", "Ironmouse Bundle", "Ninja Bundle", "Jellie Bundle",
         "Nick Eh 30 Bundle", "Messi Bundle", "Olivia Rodrigo Bundle",
         "Hoshimachi Suisei Bundle",
         "The Mandalorian (Pen & Ink) Bundle", "The Clone Wars Bundle", "Slim Shady Bundle"]
SAY = {"Treasure rates — including the Pirate Token —  are increased": "Treasure rates, including the Pirate Token, are increased", "(10x w/ 2x Golden Week Boost)": "or 10 times with the double Golden Week Boost", "Anakin Skywalker (Clone Wars)": "Anakin Skywalker", "Ahsoka Tano (Clone Wars)": "Ahsoka Tano",
       "The Mandalorian (Pen & Ink)": "The Mandalorian Pen and Ink", " & ": " and ", "Ali-A": "Ali A", "Eh 30": "Eh Thirty",
       "SOUR Olivia Rodrigo": "Sour Olivia Rodrigo", "A$AP": "A Sap", "11:20 AM ET until 1:20 PM ET": "11:20 AM until 1:20 PM Eastern", "1:20 PM ET": "1:20 PM Eastern", "’Brella": "Brella", "2:00 PM ET": "2 PM Eastern",
       "11:20am ET - 1:20pm ET": "11:20 AM to 1:20 PM Eastern", "10x": "10 times", "20x": "20 times",
       "12/5": "December 5th", "v43.11": "version 43 point 11", "43.11": "43 point 11"}

# ---- week file
tiles, builds, places = {}, {}, {}
for f in sorted(glob.glob(os.path.join(HIST, "*-news.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d <= LAST:
        for t in json.load(open(f))["data"]["br"]["motds"]:
            tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})["days"].append(d)
AM = os.path.join(HERE, "sources", "news-1113utc.json")   # today's 11:13 UTC snapshot, saved before the 15:41 UTC fetch replaced it
for t in json.load(open(AM))["data"]["br"]["motds"]:
    e = tiles.setdefault(t["title"], {"title": t["title"], "body": t["body"], "days": []})
    if LAST not in e["days"]:
        e["days"].append(LAST)
for f in sorted(glob.glob(os.path.join(HIST, "*-build.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d <= LAST:
        builds[d] = json.load(open(f))["data"]["build"]
for f in sorted(glob.glob(os.path.join(HIST, "*-map.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d <= LAST:
        places[d] = sorted(p["name"] for p in json.load(open(f))["data"]["pois"])
days = sorted(builds)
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
week = {"note": f"Daily snapshots {FIRST}..{LAST}: Epic's Battle Royale news tiles, build and map places (sources/history/), and the Item Shop "
                "bundles from the saved reset snapshots (shop/archive/). in/out = Epic's in-date and out-date for the listing.",
        "tiles": list(tiles.values()), "builds": builds, "place_counts": {d: len(v) for d, v in places.items()}, "bundles": bundles}
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
json.dump(week, open(os.path.join(HERE, "sources", "week-news.json"), "w"), indent=1, ensure_ascii=False)
man = json.load(open(os.path.join(SRC, "manifest.json")))
fetched = next(f["fetched_utc"] for f in man["files"] if f["file"] == "news.json")
for f in ("news.json", "build.json", "map.json"):
    shutil.copy(os.path.join(SRC, f), os.path.join(HERE, "sources", f))
files = [f for f in man["files"] if f["file"] in ("news.json", "build.json", "map.json")]
files.append({"file": "week-news.json", "source": f"News tiles, builds, map places and Item Shop bundles per day {FIRST}..{LAST}",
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
    m = {"11": "November", "12": "December"}[d[5:7]]
    return f"{m} {n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def art(name):
    """featured (else icon) art of an outfit, looked up by its exact name; returns (rel path, local path, id)"""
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
    s = {"type": "items", "p": len(phrases), "title": label or name.replace(" Bundle", ""), "items": [{"img": art(i)[0], "name": i, "rarity": "epic", "price": None} for i in o]}
    if chapter:
        s["chapter"] = chapter
    segs.append(s)
    claims.append({"text": f"{name}: in {b['in']}, {b['finalPrice']} (listed {b['regularPrice']}), {len(b['items'])} items, out {b['out']}, in today's shop {b['in_todays_shop']}; outfits {o}",
                   "source": "week-news.json", "match": [name, f'"finalPrice": {b["finalPrice"]}', f'"regularPrice": {b["regularPrice"]}', b["out"]] + o})
    return b, o
# ---- facts checked up front
vs = {b.split("Release-")[1].split("-")[0] for b in builds.values()}
assert len(vs) == 1 and len(days) == 7, (vs, days)
v = vs.pop()
assert len({tuple(p) for p in places.values()}) == 1
END, FTH, NEW, GCD = "Chapter End Event on Saturday, 12/5", "Final Treasure Hours at 11:20 AM ET", "A New Era Begins", "Golden Community Day - Live Now"
NOW = {t["title"] for t in json.load(open(os.path.join(SRC, "news.json")))["data"]["br"]["motds"]}
assert {END, FTH, NEW, GCD} <= NOW, NOW
assert tiles[FTH]["days"] == [LAST] and tiles[GCD]["days"] == [LAST] and "A$AP Rocky Outfits" not in NOW
assert tiles["Unvaulted Loot Ahoy"]["days"] == [FIRST]
assert tiles["Monkey D. Luffy, Nami, and Usopp Outfits"]["days"][-1] == "2026-12-01"
assert tiles["Devil Fruits Across the Island"]["days"][-1] == "2026-12-04"
assert tiles["A$AP Rocky Outfits"]["days"] == [LAST]
assert tiles["Final Treasure Hours This Saturday"]["days"][-1] == LAST
assert tiles["TWINDRILL DIVA Music Pass"]["days"] == days
for n in PICKS:
    assert len(outfits(n)) >= 1, n

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "FORTNITE THIS WEEK", "lines": ["The Chapter 7 finale", f"and {len(PICKS)} collabs"]})
ph(f"Battle Royale Chapter 7 gets its epic conclusion today, Epic says Battle Royale is evolving, and the Item Shop dropped {len(PICKS)} collabs, from Scott Pilgrim and Black Clover to Messi, Olivia Rodrigo and The Clone Wars.")
ph(f"This is everything that happened from {day(FIRST)} to {day(LAST)}, straight from Epic's in-game news and Item Shop.", 0.25)
ph("Let's get into it!", 0.4)
claims.append({"text": "Hook: Chapter 7 conclusion today, Battle Royale is evolving, collabs that went live this week", "source": "week-news.json",
               "match": ["epic conclusion of Battle Royale Chapter 7", "Battle Royale is evolving!", "Scott Pilgrim Bundle", "Black Clover Bundle",
                         "Messi Bundle", "Olivia Rodrigo Bundle", "The Clone Wars Bundle"]})

# ---- the finale
quote("The finale", END,
      ["Join Hope, Jonesy, and more of reality's heroes for the epic conclusion of Battle Royale Chapter 7",
       "that kicks off with a pre-show adventure at 1:20 PM ET.",
       "Join the Out of Time End Event before the 2:00 PM ET start time to be granted 1 of 5 Golden Captain's Outfits you haven't yet collected."],
      f"The biggest tile all week, up since {day(tiles[END]['days'][0])}: the Chapter End Event, on Saturday, December 5th. That's today.")
ph("So the pre-show was set for 1:20 Eastern, and the event itself for 2 PM Eastern, which is 1 PM Central.", 0.3)
quote(None, FTH,
      ["Hunt down unvaulted Treasure during the Final Treasure Hours!",
       "Treasure rates — including the Pirate Token —  are increased from 11:20 AM ET until 1:20 PM ET when doors open for the Out of Time Chapter End Event,"],
      "Right before it, one last round of Treasure Hours. Epic posted this tile this morning.")
quote(None, GCD,
      ["Golden Community Day begins now!",
       "Your Golden style for the Community ’Brella will be granted with the next Season."],
      "And one more tile went up today: Golden Community Day, live now.")
quote(None, NEW, [tiles[NEW]["body"].split("! ")[0] + "!", tiles[NEW]["body"].split("! ")[1]],
      f"And what comes next? This tile has been up since {day(tiles[NEW]['days'][0])}. It's called A New Era Begins.")
ph("December 5th is today. That's all Epic's news says about it so far, so we'll find out together.", 0.3)

# ---- tiles that came and went
segs.append({"type": "stat", "p": len(phrases), "chapter": "News in and out", "big": str(len(tiles)), "label": "news tiles this week"})
ph(f"{len(tiles)} different news tiles were up at some point this week. Here's what came and went.", 0.25)
claims.append({"text": f"{len(tiles)} tiles this week", "source": "week-news.json", "match": list(tiles)})
ph(f"Unvaulted Loot Ahoy was up for one day, {day(FIRST)}, for Captain's Day: the Arc-Lightning Gun, Slapperoni Pizza and Seven Sliders, unvaulted across the Island.", 0.25)
claims.append({"text": "Unvaulted Loot Ahoy only on the first day", "source": "week-news.json",
               "match": ["Unvaulted Loot Ahoy", "Captain's Day has arrived!", "Arc-Lightning Gun, Slapperoni Pizza, and Seven Sliders"]})
ph("The Straw Hats tile, for the Monkey D. Luffy, Nami and Usopp Outfits, was last up on December 1st.", 0.2)
ph("And Devil Fruits Across the Island, the Gum-Gum Fruit and the Flame-Flame Fruit, was last up yesterday, December 4th.", 0.25)
claims.append({"text": "Straw Hats tile until 12-01, Devil Fruits until 12-04", "source": "week-news.json",
               "match": ["Monkey D. Luffy, Nami, and Usopp Outfits", "Devil Fruits Across the Island", "Gum-Gum Fruit", "Flame-Flame Fruit"]})
quote(None, "A$AP Rocky Outfits", ["Drop into Lord Flacko Jodye's dimension with reactive Outfits that react to beats and get fly."],
      "And one tile was up this morning and is already gone: A$AP Rocky Outfits.")
ph("And the TWINDRILL DIVA Music Pass, with Kasane Teto, stayed up every day of the week.", 0.3)
claims.append({"text": "TWINDRILL DIVA all week", "source": "week-news.json", "match": ["TWINDRILL DIVA Music Pass", "Kasane Teto"]})

# ---- the game
segs.append({"type": "stat", "p": len(phrases), "chapter": "The game", "big": f"v{v}", "label": "all week"})
ph(f"The game itself stayed put all week, up to this morning: version {v} every day, and the official map still had the same {len(places[LAST])} places.", 0.3)
claims.append({"text": f"Build {v} every day {FIRST}..{LAST}; {len(places[LAST])} places unchanged", "source": "week-news.json",
               "match": [f"Release-{v}", f'"{LAST}": {len(places[LAST])}', f'"{FIRST}": {len(places[FIRST])}']})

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
    ph(f"{lead} {'' if short.startswith('The ') else 'the '}{short} Bundle." if o == [short] else f"{lead} {short}, with {names(o)}.", 0.15)
    ph(f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It's {still}." if b["out"] >= LAST else
       f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It was in the shop until {day(b['out'])}.", 0.25)
    if not code_done and d >= "2026-12-01":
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
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Chapter 7 finale", f"{len(PICKS)} collabs"]})
ph(f"Quick recap. The Chapter 7 End Event and the final Treasure Hours today, Battle Royale is evolving, and {len(PICKS)} collabs in the shop.", 0.2)
ph("Still in the shop after today: " + ", ".join(n.replace(" Bundle", "") for n in still_now[:-1]) + f" and {still_now[-1].replace(' Bundle', '')}.", 0.25)
claims.append({"text": f"Out after {LAST}: {still_now}", "source": "week-news.json", "match": still_now})
ph("Which collab was your favorite this week? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

json.dump({"title": f"Fortnite This Week: the Chapter 7 Finale and {len(PICKS)} Collabs", "map": "blank",
           "caption": "#EpicPartner Everything that happened in Fortnite this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteNews",
           "claims": claims, "segments": segs}, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = "Fortnite This Week 🏆 Chapter 7 Finale, Scott Pilgrim, Messi & The Clone Wars (Nov 29 - Dec 5)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that happened in Fortnite this week 🏆 the Chapter End Event, the final Treasure Hours and Golden Community Day on 12/5, "
                      "A New Era Begins (Battle Royale is evolving!), the news tiles that came and went, "
                      f"and {len(PICKS)} collabs in the Item Shop: " + ", ".join(n.replace(' Bundle', '') for n in PICKS) +
                      ", with every price and which ones are still in the shop. Straight from Epic's in-game news and Item Shop.\n\n"
                      "Which collab was your favorite? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteNews #FortniteItemShop",
           "tags": ["fortnite", "fortnite news", "fortnite this week", "fortnite chapter 7 end event", "fortnite out of time", "fortnite collabs", "fortnite item shop", "fortnite clone wars"],
           "thumb": {"lines": ["CHAPTER 7"], "big": "FINALE", "chip": "OUT OF TIME 12/5", "chars": [art("Hope")[1], art("Scott Pilgrim")[1]]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

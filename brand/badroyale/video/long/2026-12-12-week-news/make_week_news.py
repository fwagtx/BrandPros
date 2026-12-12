"""Generate the "Fortnite This Week" long video (Dec 6 - Dec 12) from the saved daily sources.

    python3 make_week_news.py      (writes long.json, vo.json, post.json, sources/, img/ next to this file)

News: the first week of the new era. v44.00 and the new 42-place map from Dec 6 (Dec 5 was v43.11 with 16 places);
the A New Era Begins Now, Win to Become an Infinite, The Hammer Is Down, Loot Fit for a Hero and Infinite Hours tiles
quoted word for word; the tiles that came and went (See Victory Up Close, More Sprite Dust and XP, Drake Outfits,
Post Malone Rolling In). Shop: the collab bundles that went live this week, with prices, from the Item Shop archive
(shop/archive/<day>.json). All folded into sources/week-news.json. Outfit art from fortnite-api.com cosmetics search
(pictures only, no facts).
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
FIRST, LAST, BEFORE = "2026-12-06", "2026-12-12", "2026-12-05"
PICKS = ["LISA Bundle", "VENTURE BUNDLE",
         "Usada Pekora & Shirakami Fubuki Bundle",
         "Gonna Have Myself A Time Bundle", "The Incredible Bundle", "SypherPK Bundle",
         "Ice and Fire Bundle", "Kai Cenat Bundle",
         "Master Chief Bundle",
         "Post Malone Bundle", "Mongraal Bundle", "Bugha Bundle", "Shang-Chi Bundle",
         "BLEACH Bundle", "Yoruichi Shihoin & Kisuke Urahara Bundle", "TMNT Bundle", "Turtle Foes Bundle", "Shredder Bundle"]
SAY = {" & ": " and ", "v44.00": "version 44", "44.00": "44", "43.11": "43 point 11", "Thor’s": "Thor's", "Cyclops’": "Cyclops'",
       "2-4 PM ET and 9-11 PM ET": "2 to 4 PM and 9 to 11 PM Eastern", "SypherPK": "Sypher P K", "TMNT": "Teenage Mutant Ninja Turtles",
       "BLEACH": "Bleach", "VENTURE": "Venture", "LISA": "Lisa", "Mjolnir": "Mjolnir", "AMP KAI": "Amp Kai", "Kai Cenat": "Kai Cenat",
       "Shang-Chi": "Shang Chi", "Krang's": "Krang's", "Zero Build": "Zero Build"}

# ---- week file
tiles, builds, places = {}, {}, {}
for f in sorted(glob.glob(os.path.join(HIST, "*-news.json"))):
    d = os.path.basename(f)[:10]
    if FIRST <= d <= LAST:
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
week = {"note": f"Daily snapshots {BEFORE}..{LAST}: Epic's Battle Royale news tiles ({FIRST}..{LAST}), build and map places "
                f"(sources/history/; {BEFORE} is the day before the week, for the change), and the Item Shop bundles from the saved "
                "reset snapshots (shop/archive/). in/out = Epic's in-date and out-date for the listing.",
        "tiles": list(tiles.values()), "builds": builds, "place_counts": {d: len(v) for d, v in places.items()}, "bundles": bundles}
os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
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
    m = {"11": "November", "12": "December"}[d[5:7]]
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
    s = {"type": "items", "p": len(phrases), "title": label or name.replace(" Bundle", "").replace(" BUNDLE", ""),
         "items": [{"img": art(i)[0], "name": i, "rarity": "epic", "price": None} for i in o]}
    if chapter:
        s["chapter"] = chapter
    segs.append(s)
    claims.append({"text": f"{name}: in {b['in']}, {b['finalPrice']} (listed {b['regularPrice']}), {len(b['items'])} items, out {b['out']}, in today's shop {b['in_todays_shop']}; outfits {o}",
                   "source": "week-news.json", "match": [name, f'"finalPrice": {b["finalPrice"]}', f'"regularPrice": {b["regularPrice"]}', b["out"]] + o})
    return b, o


# ---- facts checked up front
vs = {builds[d].split("Release-")[1].split("-")[0] for d in days}
assert len(vs) == 1 and len(days) == 7, (vs, days)
v = vs.pop()
vb = builds[BEFORE].split("Release-")[1].split("-")[0]
assert vb == "43.11" and v == "44.00", (vb, v)
assert len({tuple(places[d]) for d in days}) == 1
NP, OP = len(places[LAST]), len(places[BEFORE])
assert (NP, OP) == (42, 16), (NP, OP)
ERA, INF, HAM, HERO, HRS = "A New Era Begins Now", "Win to Become an Infinite", "The Hammer Is Down", "Loot Fit for a Hero", "Infinite Hours This Saturday"
NOW = {t["title"] for t in json.load(open(AM))["data"]["br"]["motds"]}
assert {ERA, INF, HAM, HERO, HRS} <= NOW, NOW
assert tiles[ERA]["days"] == days and tiles[INF]["days"] == days and tiles[HAM]["days"] == days
assert tiles[HERO]["days"][0] == "2026-12-09" and tiles[HRS]["days"] == [LAST]
assert tiles["See Victory Up Close"]["days"][-1] == "2026-12-08"
assert tiles["More Sprite Dust and XP"]["days"] == ["2026-12-07"]
assert tiles["Drake Outfits"]["days"][-1] == "2026-12-11" and "Drake Outfits" not in NOW
assert tiles["Post Malone Rolling In"]["days"] == ["2026-12-10"]
for n in PICKS:
    assert len(outfits(n)) >= 1, n

# ---- intro
segs.append({"type": "title", "p": 0, "kicker": "FORTNITE THIS WEEK", "lines": ["A new era begins", f"and {len(PICKS)} collabs"]})
ph(f"A brand new map, Thor's hammer on the Continent, Infinite Hours today, and {len(PICKS)} collabs in the Item Shop, from Master Chief and Post Malone to Bleach and the Ninja Turtles.")
ph(f"This is everything that happened in the first week of the new era, from {day(FIRST)} to {day(LAST)}, straight from Epic's in-game news and Item Shop.", 0.25)
ph("Let's get into it!", 0.4)
claims.append({"text": "Hook: new map, Mjolnir, Infinite Hours today, collabs that went live this week", "source": "week-news.json",
               "match": ["Mjolnir is unlocked and waiting on the Continent", "Infinite Hours power up this Saturday", "Master Chief Bundle",
                         "Post Malone Bundle", "BLEACH Bundle", "TMNT Bundle"]})

# ---- the new era
segs.append({"type": "stat", "p": len(phrases), "chapter": "A new era", "big": f"v{v}", "label": f"{NP} places on the map"})
ph(f"It started on {day(FIRST)}. The game jumped from version {vb} to version {v}, and the official map went from {OP} places to {NP}.", 0.25)
ph(f"It stayed on version {v}, with the same {NP} places, every day since.", 0.3)
claims.append({"text": f"Build {vb} on {BEFORE}, {v} every day {FIRST}..{LAST}; places {OP} -> {NP}", "source": "week-news.json",
               "match": [f"Release-{vb}", f"Release-{v}", f'"{BEFORE}": {OP}', f'"{FIRST}": {NP}', f'"{LAST}": {NP}']})
quote(None, ERA, [tiles[ERA]["body"].split("! ")[0] + "!", tiles[ERA]["body"].split("! ")[1]],
      "And Epic's main news tile, up all week, is called A New Era Begins Now.")
quote(None, INF,
      ["Lock in a Victory to become an Infinite, then invade an ongoing match with the same loadout and slightly increased shields.",
       "Every win raises the Infinite level,",
       "the Run picks up right where it left off."],
      "So what's an Infinite? This tile explains it.")
ph("So you win, you jump straight into another match as an Infinite, and every win levels you up.", 0.3)

# ---- tiles that came and went
segs.append({"type": "stat", "p": len(phrases), "chapter": "News in and out", "big": str(len(tiles)), "label": "news tiles this week"})
ph(f"{len(tiles)} different news tiles were up at some point this week. Here's what came and went.", 0.25)
claims.append({"text": f"{len(tiles)} tiles this week", "source": "week-news.json", "match": list(tiles)})
quote(None, "See Victory Up Close",
      ["Battle Royale First-Person is a limited-time Zero Build mode, played entirely from behind the sights."],
      f"See Victory Up Close was up from {day(FIRST)} to {day('2026-12-08')}.")
ph(f"More Sprite Dust and XP was up for just one day, {day('2026-12-07')}: double Sprite Dust and XP, plus boosted Sprite Chests.", 0.25)
claims.append({"text": "More Sprite Dust and XP only on 12-07", "source": "week-news.json",
               "match": ["More Sprite Dust and XP", "double Sprite Dust and XP, plus boosted Sprite Chests"]})
ph(f"Drake Outfits, the Drizzy, The Boy and the Drake Outfit, was up from {day(FIRST)} until yesterday, {day('2026-12-11')}.", 0.2)
ph(f"And Post Malone Rolling In was up for one day, {day('2026-12-10')}: the many eras of Post Malone hit the Island December 10.", 0.3)
claims.append({"text": "Drake Outfits 12-06..12-11, Post Malone Rolling In only 12-10", "source": "week-news.json",
               "match": ["Drake Outfits", "Drizzy, The Boy, or the Drake Outfit", "Post Malone Rolling In",
                         "The many eras of Post Malone hit the Island December 10"]})

# ---- marvel loot
quote("Marvel loot", HAM, ["Wield the power of Thor!", "Mjolnir is unlocked and waiting on the Continent.", "Track it down to bring the thunder."],
      "Now the loot. The Hammer Is Down has been up all week.")
quote(None, HERO, ["Marvel weaponry has hit the Continent!", "Track down Thor’s Stormbreaker, Gambit’s Cards, and Cyclops’ Visor"],
      f"And on {day(tiles[HERO]['days'][0])}, more Marvel gear joined it: Loot Fit for a Hero.")

# ---- infinite hours today
quote("Infinite Hours today", HRS,
      ["Infinite Hours power up this Saturday, 2-4 PM ET and 9-11 PM ET!",
       "Hunt Infinites and track down unvaulted Sprite variants in Battle Royale and limited-time First Person Battle Royale.",
       "Drop in with the Infinite Stampede SMG and earn double progress on the Infinite Progression Track."],
      "And one tile went up today: Infinite Hours This Saturday. That's today.")
ph("In Central time that's 1 to 3 PM and 8 to 10 PM, so the evening round is still ahead.", 0.4)
claims.append({"text": "2-4 PM ET = 1-3 PM CT, 9-11 PM ET = 8-10 PM CT", "source": "week-news.json", "match": ["2-4 PM ET and 9-11 PM ET"]})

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
    short = n.replace(" Bundle", "").replace(" BUNDLE", "")
    still = f"still in the shop until {day(b['out'])}" if b["out"] > LAST else ("in the shop until today" if b["out"] == LAST else f"gone after {day(b['out'])}")
    ph(f"{lead} {'' if short.startswith('The ') else 'the '}{short} Bundle." if o == [short] or all(x in short for x in o) else f"{lead} {short}, with {names(o)}.", 0.15)
    ph(f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It's {still}." if b["out"] >= LAST else
       f"{b['finalPrice']:,} V-Bucks, listed at {b['regularPrice']:,}. It was in the shop until {day(b['out'])}.", 0.25)
    if not code_done and d >= "2026-12-09":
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
segs.append({"type": "title", "p": len(phrases), "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["A new era", f"{len(PICKS)} collabs"]})
ph(f"Quick recap. Version {v} and a {NP}-place map, Infinites, Mjolnir and the Marvel loot, Infinite Hours today, and {len(PICKS)} collabs in the shop.", 0.2)
sn = [n.replace(" Bundle", "").replace(" BUNDLE", "") for n in still_now]
ph("Still in the shop after today: " + ", ".join(sn[:-1]) + f" and {sn[-1]}.", 0.25)
claims.append({"text": f"Out after {LAST}: {still_now}", "source": "week-news.json", "match": still_now})
ph("Which collab was your favorite this week? Tell me in the comments!", 0.4)
segs.append({"type": "code", "p": len(phrases)})
ph("Use code BAD in the Item Shop. It really helps the channel.", 0.25)
ph("Thank you for watching! Follow for more daily content.", 0.6)

json.dump({"title": f"Fortnite This Week: A New Era and {len(PICKS)} Collabs", "map": "blank",
           "caption": "#EpicPartner Everything that happened in Fortnite this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteNews",
           "claims": claims, "segments": segs}, open(os.path.join(HERE, "long.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": phrases}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
yt = "Fortnite This Week 🏆 New Era, Mjolnir, Master Chief, BLEACH & TMNT (Dec 6 - Dec 12)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": f"#EpicPartner Everything that happened in Fortnite in the first week of the new era 🏆 version {v} and the new {NP}-place map, "
                      "Win to Become an Infinite, Mjolnir and the Marvel loot (Stormbreaker, Gambit's Cards, Cyclops' Visor), "
                      "Infinite Hours this Saturday, the news tiles that came and went, "
                      f"and {len(PICKS)} collabs in the Item Shop: " + ", ".join(n.replace(' Bundle', '').replace(' BUNDLE', '') for n in PICKS) +
                      ", with every price and which ones are still in the shop. Straight from Epic's in-game news and Item Shop.\n\n"
                      "Which collab was your favorite? 👇\n\nUse code BAD in the Item Shop 💛\n\n{chapters}\n\n#Fortnite #FortniteNews #FortniteItemShop",
           "tags": ["fortnite", "fortnite news", "fortnite this week", "fortnite new era", "fortnite infinite", "fortnite mjolnir",
                    "fortnite collabs", "fortnite item shop", "fortnite bleach", "fortnite tmnt"],
           "thumb": {"lines": ["A NEW ERA"], "big": "INFINITE", "chip": f"+{len(PICKS)} SHOP COLLABS",
                     "chars": [art("Master Chief")[1], art("Ichigo Kurosaki")[1]]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print(len(phrases), "phrases,", len(segs), "segments,", len(claims), "claims,", sum(len(p["text"].split()) for p in phrases), "words")

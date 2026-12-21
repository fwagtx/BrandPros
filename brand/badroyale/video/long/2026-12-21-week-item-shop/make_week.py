"""Builds brand/badroyale/video/long/2026-12-21-week-item-shop (run from repo root).

Facts: brand/badroyale/shop/archive/<day>.json (one Item Shop snapshot per reset, saved by the SHOP run) for
2026-12-15..2026-12-21 -> sources/week.json; today's shop.json; and the Chapter 1 'Introduced in' lines for the
week's outfits from Epic's cosmetics data (fortnite-api.com /v2/cosmetics/br, fetched today) -> sources/og.json.
Claims match their exact text. Outfit art comes from the same cosmetics data (pictures only, no facts).

    python3 make_week.py /path/to/cosmetics-br.json <fetched_utc>
"""
import glob
import json
import os
import sys
import urllib.request

FIRST, LAST = "2026-12-15", "2026-12-21"
D = "brand/badroyale/video/long/2026-12-21-week-item-shop"
REL = "../../badroyale/video/long/2026-12-21-week-item-shop"
COS, COS_FETCHED = sys.argv[1], sys.argv[2]
os.makedirs(D + "/sources", exist_ok=True)
os.makedirs(D + "/img", exist_ok=True)

# ---- sources ----
week = {"note": f"Daily Item Shop snapshots saved by the SHOP run at each reset, {FIRST} to {LAST}. "
                "in/out = Epic's in-date and out-date for the listing; items = [name, type, rarity].", "shop_days": {}}
for f in sorted(glob.glob("brand/badroyale/shop/archive/*.json")):
    d = json.load(open(f))
    if FIRST <= d["date"] <= LAST:
        week["shop_days"][d["date"]] = d["entries"]
assert len(week["shop_days"]) == 7, sorted(week["shop_days"])
json.dump(week, open(D + "/sources/week.json", "w"), indent=1, ensure_ascii=False)
shop_now = json.load(open(f"brand/badroyale/shop/{LAST}/shop.json"))
json.dump(shop_now, open(D + f"/sources/shop-{LAST}.json", "w"), indent=1, ensure_ascii=False)
m_now = json.load(open(f"brand/badroyale/shop/{LAST}/manifest.json"))
fetched_now = next(f["fetched_utc"] for f in m_now["files"] if f["file"] == "shop.json")

outfit_days = {}
for day_, entries in week["shop_days"].items():
    for e in entries:
        for i in e["items"]:
            if i[1] == "outfit":
                outfit_days.setdefault(i[0], set()).add(day_)
allc = [c for c in json.load(open(COS))["data"] if (c.get("type") or {}).get("value") == "outfit"]
BYNAME = {}
for c in allc:
    BYNAME.setdefault(c["name"], c)
og = []
for c in allc:
    if c["name"] in outfit_days and (c.get("introduction") or {}).get("chapter") == "1" and c["name"] not in [o["name"] for o in og]:
        og.append({"name": c["name"], "introduction": c["introduction"]["text"], "shop_days": sorted(outfit_days[c["name"]])})
json.dump({"note": f"Outfits in the Item Shop {FIRST}..{LAST} (shop/archive) whose Epic cosmetics data says 'Introduced in Chapter 1'.",
           "outfits": og}, open(D + "/sources/og.json", "w"), indent=1, ensure_ascii=False)
json.dump({"via": "fortnite-api.com (mirror of Epic's Item Shop and cosmetics data)", "files": [
    {"file": "week.json", "source": f"Item Shop archive {FIRST}..{LAST} (one snapshot per reset)",
     "url": "https://fortnite-api.com/v2/shop", "fetched_utc": fetched_now,
     "note": "fetched_utc is the newest snapshot in the file (today's reset); older days are the saved snapshots of their own resets"},
    {"file": f"shop-{LAST}.json", "source": f"Item Shop for {LAST}", "url": "https://fortnite-api.com/v2/shop", "fetched_utc": fetched_now},
    {"file": "og.json", "source": "Epic cosmetics data: 'Introduced in' line of each Chapter 1 outfit in the week's shop",
     "url": "https://fortnite-api.com/v2/cosmetics/br", "fetched_utc": COS_FETCHED}]},
    open(D + "/sources/manifest.json", "w"), indent=1)

# ---- bundles of the week, read from the archive (never typed by hand) ----
B = {}
for day_, entries in week["shop_days"].items():
    for e in entries:
        if e.get("bundle"):
            B.setdefault(e["bundle"], e)


def bundle(name):
    e = B[name]
    return e, f'"final": {e["final"]}, "regular": {e["regular"]}, "in": "{e["in"]}", "out": "{e["out"]}"'


RAR = {}
for es in week["shop_days"].values():
    for e in es:
        for i in e["items"]:
            RAR.setdefault(i[0], i[2])
FN = {}


def it(name, price=None):
    c = BYNAME[name]
    url = c["images"].get("featured") or c["images"]["icon"]
    fn = c["id"].lower() + ".png"
    p = f"{D}/img/{fn}"
    if not os.path.exists(p):
        open(p, "wb").write(urllib.request.urlopen(url, timeout=60).read())
        from PIL import Image
        Image.open(p).convert("RGBA").save(p)  # palette PNGs render blank
    FN[name] = fn
    o = {"img": f"{REL}/img/{fn}", "name": name, "rarity": RAR.get(name, "epic")}
    if price:
        o["price"] = price
    return o


P, S, C = [], [], []
SAY = {" & ": " and ", "MrBeast6000": "Mr Beast 6000", "MrBeast": "Mr Beast", "Ant-Man": "Ant Man", "Kōji": "Koji",
       "Avengers: Doomsday": "Avengers Doomsday", "Dune: Part Three": "Dune Part Three", "Fa-la-la-la-Fishstick": "Fa la la la Fishstick",
       "Season X": "Season Ten", "Yee-Haw!": "Yee-Haw", "Tfue": "T fue", "Seafue": "Sea fue", "Quagmire": "Quagmire"}


def say(text, pause=0.25):
    d = {"text": text, "pause": round(pause + 0.1, 2)}
    s = text
    for k, v in SAY.items():
        s = s.replace(k, v)
    if s != text:
        d["say"] = s
    P.append(d)
    return len(P) - 1


def claim(text, *match, src="week.json"):
    C.append({"text": text, "source": src, "match": list(match)})


def day(d):
    m, n = {"11": "November", "12": "December", "01": "January"}[d[5:7]], int(d[8:])
    return f"{m} {n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def vb(n):
    return f"{n:,}"


def until(e):
    if e["out"] > LAST:
        return f"it's in the shop until {day(e['out'])}"
    if e["out"] == LAST:
        return "today is its last day"
    return f"it was in the shop until {day(e['out'])}"


def outs(name, k=4):
    return [i[0] for i in B[name]["items"] if i[1] == "outfit"][:k]


def names(o):
    return o[0] if len(o) == 1 else ", ".join(o[:-1]) + " and " + o[-1]


def show(name, outfits=None, title=None, chapter=None):
    e, m = bundle(name)
    outfits = outfits or outs(name)
    assert outfits and all(o in [i[0] for i in e["items"]] for o in outfits), (name, outfits)
    if not title:
        short = name.replace(" Bundle", "").replace(" & ", " + ")
        title = f"{short} · {vb(e['final'])} V-Bucks"
        if len(title) > 34:
            title = f"{short} · {vb(e['final'])}"
        if len(title) > 34:
            title = short
    s = {"type": "items", "p": len(P), "title": title, "items": [it(o) for o in outfits]}
    if chapter:
        s["chapter"] = chapter
    S.append(s)
    claim(f"{name}: {e['final']} (listed {e['regular']}), in {e['in']} out {e['out']}", name, m, *outfits)
    return e


new_b = sorted(k for k, v in B.items() if FIRST <= v["in"] <= LAST and k.lower().endswith(("bundle", "pack")))
assert len(new_b) == 36, len(new_b)
FG, BB, TT, SB = "Family Guy Bundle", "Bikini Bottom Ice Spice & Patrick Star Bundle", "Triple Threat Bundle", "SpongeBob SquarePants Bundle"
tops = sorted(k for k in new_b if B[k]["final"] == max(B[x]["final"] for x in new_b))
assert tops == [FG], tops
big = max(new_b, key=lambda k: B[k]["regular"])
gap = max(new_b, key=lambda k: B[k]["regular"] - B[k]["final"])
assert big == gap == BB, (big, gap)
most = sorted(k for k in new_b if len(B[k]["items"]) == max(len(B[x]["items"]) for x in new_b))
assert most == [TT], most
longest = sorted(k for k in new_b if B[k]["out"] == max(B[x]["out"] for x in new_b))
assert longest == [FG, "Lois Griffin Bundle"], longest

# ---------------- script ----------------
p = say("This is this week's Fortnite Item Shop! Family Guy, SpongeBob, MrBeast, Doctor Doom, Dune and Tfue, all in one week.")
say(f"Seven days of the shop, from {day(FIRST)} to {day(LAST)}, with every price, straight from Epic's own Item Shop data.")
say("Let's get into it!", 0.4)
S.append({"type": "title", "p": p, "kicker": "DEC 15 - DEC 21", "lines": ["This Week's", "Item Shop"]})
claim("Hook names are bundles with an in-date this week", FG, BB, "MrBeast Bundle", "Avengers: Doomsday Bundle", "Dune: Part Three Bundle", "Tfue Bundle")

# 1. priciest
p = say("First, the priciest new bundle of the week.")
S.append({"type": "title", "p": p, "chapter": "Priciest bundle", "kicker": "PRICIEST", "lines": ["Family Guy", f"{vb(B[FG]['final'])} V-Bucks"]})
e = show(FG, title=f"Family Guy · {vb(B[FG]['final'])} V-Bucks")
say(f"The Family Guy Bundle, with {names(outs(FG))}. {len(e['items'])} items for {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}.")
lg = show("Lois Griffin Bundle")
say(f"It dropped today, next to the Lois Griffin Bundle for {vb(lg['final'])}. Both are in the shop until {day(e['out'])}, the longest of anything new this week.", 0.4)
claim("Family Guy and Lois Griffin bundles have the latest out date of the week's new bundles", FG, "Lois Griffin Bundle", f'"out": "{e["out"]}"')

# 2. biggest listed price / gap
p = say("The biggest listed price of the week went to Bikini Bottom.")
S.append({"type": "title", "p": p, "chapter": "Biggest gap", "kicker": "BIGGEST GAP", "lines": ["Bikini Bottom", f"{vb(B[BB]['regular'] - B[BB]['final'])} under"]})
bb = show(BB, title=f"Ice Spice + Patrick · {vb(B[BB]['final'])}")
say(f"The Bikini Bottom Ice Spice and Patrick Star Bundle. Listed at {vb(bb['regular'])} V-Bucks, it was {vb(bb['final'])}.")
sb, sbm = bundle(SB)
say(f"That's {vb(bb['regular'] - bb['final'])} under the listed price, the biggest gap of the week. The SpongeBob SquarePants Bundle came out the same day, for {vb(sb['final'])}.")
say(f"Both went live on {day(bb['in'])}, and both were in the shop until {day(bb['out'])}.", 0.4)
assert sb["in"] == bb["in"] and sb["out"] == bb["out"]
claim("Bikini Bottom bundle has the highest listed price and biggest gap; SpongeBob SquarePants Bundle same in/out", BB, SB, sbm)

# 3. most items
tt = show(TT, chapter="Most items")
say(f"The most items in one new bundle: {len(tt['items'])}, in the Triple Threat Bundle, with {names(outs(TT))}, for {vb(tt['final'])}, listed at {vb(tt['regular'])}.", 0.4)

# 4. day by day
p = say("Now the rest of the big ones, day by day.")
S.append({"type": "title", "p": p, "chapter": "Day by day", "kicker": "DAY BY DAY", "lines": ["The week's", "big drops"]})
th = show("Thunderbolts Bundle", outs("Thunderbolts Bundle", 2))
am = show("Ant-Man Bundle")
lk = show("Loki Bundle")
assert th["in"] == am["in"] == lk["in"] == "2026-12-15"
say(f"On {day(th['in'])}, Marvel: the Thunderbolts Bundle for {vb(th['final'])}, listed at {vb(th['regular'])}, the Ant-Man Bundle for {vb(am['final'])}, and the Loki Bundle for {vb(lk['final'])}.")
db = show("David Beckham Bundle")
gl = show("Glimmer Bundle")
gs = show("Girlies Squad Locker Bundle")
assert db["in"] == gl["in"] == gs["in"] == "2026-12-16"
say(f"On {day(db['in'])}, the David Beckham Bundle, with {names(outs('David Beckham Bundle'))}, for {vb(db['final'])}. Plus the Glimmer Bundle for {vb(gl['final'])}, and the Girlies Squad Locker Bundle for {vb(gs['final'])}.")
mb = show("MrBeast Bundle")
mb6 = show("MrBeast6000 Bundle")
nc = show("Nutcracker Bundle")
assert mb["in"] == mb6["in"] == nc["in"] == "2026-12-17"
say(f"On {day(mb['in'])}, the MrBeast Bundle for {vb(mb['final'])} and the MrBeast6000 Bundle for {vb(mb6['final'])}. And the Nutcracker Bundle, with {names(outs('Nutcracker Bundle'))}, for {vb(nc['final'])}.", 0.3)

p = say("If you're grabbing any of these, use code BAD in the Item Shop. It really helps the channel.", 0.4)
S.append({"type": "code", "p": p})

ad = show("Avengers: Doomsday Bundle", ["Doctor Doom (Avengers: Doomsday)", "Cyclops (Avengers: Doomsday)"], chapter=day("2026-12-18"))
tr = show("Tuff & Rudy Bundle")
assert ad["in"] == tr["in"] == "2026-12-18"
say(f"On {day(ad['in'])}, the Avengers: Doomsday Bundle, with Doctor Doom and Cyclops, for {vb(ad['final'])}, listed at {vb(ad['regular'])}. It's in the shop until {day(ad['out'])}.")
say(f"Same day, the Tuff and Rudy Bundle for {vb(tr['final'])}.", 0.25)
du = show("Dune: Part Three Bundle", chapter=day("2026-12-19"))
sm = show("Snow Miku Bundle")
assert du["in"] == sm["in"] == "2026-12-19"
say(f"On {day(du['in'])}, the Dune: Part Three Bundle, with Chani and Paul Atreides, for {vb(du['final'])}, listed at {vb(du['regular'])}, also until {day(du['out'])}. And the Snow Miku Bundle for {vb(sm['final'])}.")
tf = show("Tfue Bundle", chapter=day("2026-12-20"))
bw = show("Belles of Winter Bundle")
assert tf["in"] == bw["in"] == "2026-12-20"
say(f"On {day(tf['in'])}, the Tfue Bundle, with Seafue and Tfue, for {vb(tf['final'])}, listed at {vb(tf['regular'])}, until {day(tf['out'])}. And the Belles of Winter Bundle, with {names(outs('Belles of Winter Bundle'))}, for {vb(bw['final'])}.")
kr = show("Krampus Bundle", chapter=day(LAST))
ny = show("Nightmare Yule Bundle")
bu = show("Bundled Up Bundle")
assert kr["in"] == ny["in"] == bu["in"] == LAST
say(f"And today, next to Family Guy: the Krampus Bundle for {vb(kr['final'])}, the Nightmare Yule Bundle, with {names(outs('Nightmare Yule Bundle'))}, for {vb(ny['final'])}, and the Bundled Up Bundle, with {names(outs('Bundled Up Bundle'))}, for {vb(bu['final'])}.", 0.4)

# budget picks
low = min(B[k]["final"] for k in new_b)
CHEAP = sorted(k for k in new_b if B[k]["final"] == low)
assert CHEAP == ["Boss Kōji Bundle", "Shining Sentinel Bundle"], CHEAP
NEXT = sorted(k for k in new_b if B[k]["final"] == 1400)
assert NEXT == ["Champion Cate Meowdy Bundle", "Fa-la-la-la-Fishstick Bundle"], NEXT
p = say("On a budget? These were the cheapest new bundles of the week.")
S.append({"type": "title", "p": p, "chapter": "Budget picks", "kicker": "BUDGET PICKS", "lines": ["1,400 V-Bucks", "or less"]})
bk = show("Boss Kōji Bundle")
ss = show("Shining Sentinel Bundle")
say(f"Two tied for the cheapest at {vb(low)} V-Bucks: the Boss Kōji Bundle, listed at {vb(bk['regular'])}, and the Shining Sentinel Bundle with Iridia Vayne, listed at {vb(ss['regular'])}.")
cm = show("Champion Cate Meowdy Bundle")
ff = show("Fa-la-la-la-Fishstick Bundle")
say(f"Then two at {vb(cm['final'])}: the Champion Cate Meowdy Bundle, and the Fa-la-la-la-Fishstick Bundle.", 0.4)

# by the numbers
p = say("A few more numbers from the week.")
S.append({"type": "title", "p": p, "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["The week", "in numbers"]})
tot = sum(B[k]["final"] for k in new_b)
avg = round(tot / len(new_b) / 100) * 100
cnt = {d: sum(1 for k in new_b if B[k]["in"] == d) for d in sorted({B[k]["in"] for k in new_b})}
nb = max(cnt.values())
busiest = [d for d in cnt if cnt[d] == nb]
assert busiest == [LAST], (busiest, cnt)
say(f"The busiest day was today, {day(LAST)}, with {nb} new bundles.")
say(f"Buying every new bundle once would cost {vb(tot)} V-Bucks. That's about {vb(avg)} a bundle on average.", 0.4)
claim(f"Busiest in-date {busiest} ({nb}); sum of finals {tot}", *[k for k in new_b if B[k]["in"] in busiest])
S.append({"type": "stat", "p": len(P), "big": str(len(new_b)), "label": "new bundles this week"})
say(f"Add it all up, and {len(new_b)} new bundles went live this week.", 0.4)
claim(f"{len(new_b)} bundles with an in date {FIRST}..{LAST}", *new_b)

# OGs
OGN = {o["name"]: o for o in og}
seas = lambda n: OGN[n]["introduction"].split("Season ")[1].rstrip(".")
BASE = sorted({n.split(" (")[0] for n in OGN})
assert len(BASE) == 27, BASE
assert len([n for n in OGN if n.startswith("Alpine Ace (")]) == 6 and len([n for n in OGN if n.startswith("Mogul Master (")]) == 6
p = say(f"Now, the OG check. {len(BASE)} different Chapter 1 outfits were in the shop this week.")
S.append({"type": "title", "p": p, "chapter": "OG check", "kicker": "OG CHECK", "lines": ["Chapter 1", "returns"]})
G1 = ["Crackshot", "Nog Ops", "Recon Expert", "Yuletide Ranger", "Alpine Ace", "Mogul Master"]
G2 = ["Scarlet Defender", "Liteshow", "Magnus", "Insight", "Riot", "Yee-Haw!"]
G3 = ["Crackabella", "Fyra", "Glimmer", "Grimbles", "Jaeger", "Krampus"]
G4 = ["Birdie", "Supersonic", "Bigfoot", "Doggo", "Plastic Patroller", "Toy Trooper"]
G5 = ["Crystal", "Frontier", "Knockout"]
assert sorted(G1 + G2 + G3 + G4 + G5) == BASE, BASE
assert [seas(n) for n in G1] == ["1", "1", "1", "1", "2", "2"]
assert [seas(n) for n in G2] == ["3", "4", "5", "6", "6", "6"]
assert [seas(n) for n in G3] == ["7"] * 6
assert [seas(n) for n in G4] == ["8", "8", "9", "9", "9", "9"]
assert [seas(n) for n in G5] == ["X"] * 3
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G1]})
say("From Chapter 1, Season 1: Crackshot, Nog Ops, Recon Expert and Yuletide Ranger. From Season 2, Alpine Ace and Mogul Master, with all six country styles each.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G2]})
say("Scarlet Defender, from Season 3. Liteshow, from Season 4. Magnus, from Season 5. And Insight, Riot and Yee-Haw!, from Season 6.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G3]})
say("Six from Season 7: Crackabella, Fyra, Glimmer, Grimbles, Jaeger and Krampus.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G4]})
say("Birdie and Supersonic, from Season 8. Bigfoot, Doggo, Plastic Patroller and Toy Trooper, from Season 9.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G5]})
say("And from Season X: Crystal, Frontier and Knockout.")
ALL7 = sorted(n for n, o in OGN.items() if len(o["shop_days"]) == 7)
assert ALL7 == ["Birdie", "Crystal", "Recon Expert", "Supersonic"], ALL7
say("Recon Expert, Birdie, Supersonic and Crystal were in the shop all seven days.", 0.4)
for n_, o_ in OGN.items():
    claim(f"{n_}: {o_['introduction']}", f'"name": "{n_}"', f'"introduction": "{o_["introduction"]}"', src="og.json")

# leaving today
LEAVE = sorted(k for k in new_b if B[k]["out"] == LAST)
assert LEAVE == ["Grumble Gang Bundle", "Kinetic Knight Bundle", "MrBeast Bundle", "MrBeast6000 Bundle"], LEAVE
p = say("Last thing: a few of this week's bundles are in the shop only until today.")
S.append({"type": "title", "p": p, "chapter": "Last day", "kicker": "LAST DAY", "lines": ["In the shop", "until Dec 21"]})
for n_ in LEAVE:
    claim(f"{n_} out {LAST}", n_, f'"out": "{LAST}"')
S.append({"type": "items", "p": len(P), "title": "Until Dec 21", "items": [it(n_) for n_ in ("MrBeast", "MrBeast6000", "Doggo", "Core Knight Talus")]})
say("Both MrBeast bundles, the Grumble Gang Bundle with Doggo, and the Kinetic Knight Bundle with Core Knight Talus.", 0.4)
claim("Grumble Gang has Doggo; Kinetic Knight has Core Knight Talus", "Grumble Gang Bundle", "Doggo", "Kinetic Knight Bundle", "Core Knight Talus")

# recap
p = say("Quick recap.")
S.append({"type": "title", "p": p, "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Family Guy · SpongeBob", "MrBeast · Dune"]})
say(f"Priciest: Family Guy, at {vb(B[FG]['final'])}. Biggest gap: Bikini Bottom. Most items: Triple Threat, with {len(B[TT]['items'])}.")
say(f"{len(new_b)} new bundles in seven days, and {len(BASE)} Chapter 1 OGs in the shop.")
say("Which bundle did you grab this week? Tell me in the comments!", 0.4)
p = say("Use code BAD in the Item Shop. It really helps the channel.")
S.append({"type": "code", "p": p})
say("Thank you for watching! Follow for more daily content.", 0.6)


def featured(name):
    it(name)
    return f"img/{FN[name]}"


json.dump({"title": "This Week's Fortnite Item Shop", "caption": "#EpicPartner Everything in the Fortnite Item Shop this week. Use code BAD in the Item Shop.\n#Fortnite #FortniteItemShop",
           "claims": C, "segments": S}, open(D + "/long.json", "w"), indent=1, ensure_ascii=False)
json.dump({"phrases": P}, open(D + "/vo.json", "w"), indent=1, ensure_ascii=False)
yt = f"This Week's Fortnite Item Shop 🛒 Family Guy, SpongeBob, MrBeast, Dune & {len(BASE)} OGs (Dec 15 - Dec 21)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that hit the Fortnite Item Shop this week 🛒 Family Guy and Lois Griffin, Bikini Bottom Ice Spice & Patrick Star, "
                      "SpongeBob SquarePants, Triple Threat, Thunderbolts, Ant-Man, Loki, David Beckham, MrBeast and MrBeast6000, the Nutcracker Bundle, "
                      "Avengers: Doomsday, Dune: Part Three, Snow Miku, Tfue, Krampus and more, "
                      f"{len(new_b)} new bundles and {len(BASE)} Chapter 1 OGs, with every price.\n\nWhich bundle did you grab this week? Tell me in the comments 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteItemShop #FamilyGuy",
           "tags": ["fortnite", "fortnite item shop", "item shop this week", "family guy fortnite", "spongebob fortnite", "mrbeast fortnite",
                    "dune fortnite", "fortnite og skins"],
           "thumb": {"lines": ["THIS WEEK"], "big": "ITEM SHOP", "chip": "DEC 15 - DEC 21",
                     "chars": [featured("Classic Peter Griffin"), featured("Bikini Bottom Ice Spice")]}}, open(D + "/post.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "phrases,", len(S), "segments,", len(C), "claims,", sum(len(x["text"].split()) for x in P), "words")

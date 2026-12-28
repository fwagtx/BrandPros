"""Builds brand/badroyale/video/long/2026-12-28-week-item-shop (run from repo root).

Facts: brand/badroyale/shop/archive/<day>.json (one Item Shop snapshot per reset, saved by the SHOP run) for
2026-12-22..2026-12-28 -> sources/week.json; today's shop.json; and the Chapter 1 'Introduced in' lines for the
week's outfits from Epic's cosmetics data (fortnite-api.com /v2/cosmetics/br, fetched today) -> sources/og.json.
Claims match their exact text. Outfit art comes from the same cosmetics data (pictures only, no facts).

    python3 make_week.py /path/to/cosmetics-br.json <fetched_utc>
"""
import glob
import json
import os
import sys
import urllib.request

FIRST, LAST = "2026-12-22", "2026-12-28"
D = "brand/badroyale/video/long/2026-12-28-week-item-shop"
REL = "../../badroyale/video/long/2026-12-28-week-item-shop"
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
# today's shop.json is not kept in git; the shop has not reset since 00:00 UTC, so fetch the same shop again
import datetime
SHOP_FILE = D + f"/sources/shop-{LAST}.json"
if not os.path.exists(SHOP_FILE):
    shop_now = json.load(urllib.request.urlopen("https://fortnite-api.com/v2/shop", timeout=60))
    assert shop_now["data"]["date"][:10] == LAST, shop_now["data"]["date"]
    json.dump(shop_now, open(SHOP_FILE, "w"), indent=1, ensure_ascii=False)
    open(D + "/shop-fetched.txt", "w").write(datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"))
fetched_now = open(D + "/shop-fetched.txt").read().strip()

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
# shop listing name -> cosmetics name, for the picture lookup only (Smiling Friends set)
for a, b in {"Allan Red": "Allan", "Charlie Dompler": "Charlie"}.items():
    BYNAME[a] = BYNAME[b]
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
       "Season X": "Season Ten", "KPop": "K-pop", "HappyHappyGal's": "Happy Happy Gal's", "KINGDOM HEARTS": "Kingdom Hearts",
       "Chun-Li": "Chun Li", "Mouse’s": "Mouse's", "Oberon’s": "Oberon's", "EXTRA POINT": "Extra Point", "ULTIMATE RUSH": "Ultimate Rush"}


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
assert len(new_b) == 48, len(new_b)
KH, LR, HW = "KINGDOM HEARTS Bundle", "Lord of the Rings Bundle", "Celebration of Hogwarts Bundle"
tops = sorted(k for k in new_b if B[k]["final"] == max(B[x]["final"] for x in new_b))
assert tops == [KH, LR], tops
most = sorted(k for k in new_b if len(B[k]["items"]) == max(len(B[x]["items"]) for x in new_b))
assert most == [KH, LR], most
assert B[KH]["regular"] == B[LR]["regular"] == 10300 and len(B[KH]["items"]) == 19
big = max(new_b, key=lambda k: B[k]["regular"])
gap = max(new_b, key=lambda k: B[k]["regular"] - B[k]["final"])
assert big == gap == HW, (big, gap)
longest = sorted(k for k in new_b if B[k]["out"] == max(B[x]["out"] for x in new_b))
assert longest == [LR], longest

# ---------------- script ----------------
p = say("This is this week's Fortnite Item Shop! Kingdom Hearts, Lord of the Rings, Street Fighter, Hogwarts, KPop Demon Hunters and Teen Titans, all in one week.")
say(f"Seven days of the shop, from {day(FIRST)} to {day(LAST)}, with every price, straight from Epic's own Item Shop data.")
say("Let's get into it!", 0.4)
S.append({"type": "title", "p": p, "kicker": "DEC 22 - DEC 28", "lines": ["This Week's", "Item Shop"]})
claim("Hook names are bundles with an in-date this week", KH, LR, "Ryu & Chun-Li Bundle", HW, "KPop Demon Hunters Bundle", "Titan Wonderland Bundle")

# 1. priciest (a tie)
p = say("First, the priciest new bundles of the week. It's a tie.")
S.append({"type": "title", "p": p, "chapter": "Priciest bundles", "kicker": "PRICIEST", "lines": ["A tie at", f"{vb(B[KH]['final'])} V-Bucks"]})
kh = show(KH, title=f"Kingdom Hearts · {vb(B[KH]['final'])} V-Bucks")
say(f"On {day(kh['in'])}, the KINGDOM HEARTS Bundle, with {names(outs(KH))}. {len(kh['items'])} items for {vb(kh['final'])} V-Bucks, listed at {vb(kh['regular'])}. It's in the shop until {day(kh['out'])}.")
lr = show(LR, title=f"Lord of the Rings · {vb(B[LR]['final'])} V-Bucks")
say(f"And today, the Lord of the Rings Bundle, with {names(outs(LR))}. Also {len(lr['items'])} items for {vb(lr['final'])}, listed at {vb(lr['regular'])}.")
say(f"Those two are also tied for the most items in one bundle this week. And Lord of the Rings stays the longest of anything new: until {day(lr['out'])}.", 0.4)
claim("KH and LotR: same final, regular and item count; LotR has the latest out date of the week's new bundles", KH, LR, f'"out": "{lr["out"]}"')

# 2. biggest gap
p = say("The biggest listed price of the week went to Hogwarts.")
S.append({"type": "title", "p": p, "chapter": "Biggest gap", "kicker": "BIGGEST GAP", "lines": ["Hogwarts", f"{vb(B[HW]['regular'] - B[HW]['final'])} under"]})
hw = show(HW, title=f"Celebration of Hogwarts · {vb(B[HW]['final'])}")
say(f"The Celebration of Hogwarts Bundle, with {names(outs(HW))}. Listed at {vb(hw['regular'])} V-Bucks, it's {vb(hw['final'])}, with {len(hw['items'])} items.")
say(f"That's {vb(hw['regular'] - hw['final'])} under the listed price, the biggest gap of the week. It went live on {day(hw['in'])}, and {until(hw)}.", 0.4)

# 3. day by day
p = say("Now the rest of the big ones, day by day.")
S.append({"type": "title", "p": p, "chapter": "Day by day", "kicker": "DAY BY DAY", "lines": ["The week's", "big drops"]})
kk = show("Holiday Kim K Bundle", chapter=day("2026-12-22"))
hh = show("HappyHappyGal's Locker Bundle")
st = show("The Sleigh Team Bundle")
assert kk["in"] == hh["in"] == st["in"] == "2026-12-22"
say(f"On {day(kk['in'])}, the Holiday Kim K Bundle for {vb(kk['final'])}, listed at {vb(kk['regular'])}, and HappyHappyGal's Locker for {vb(hh['final'])}. Plus The Sleigh Team Bundle, with {names(outs('The Sleigh Team Bundle'))}, for {vb(st['final'])}.")
sf = show("Smiling Friends Bundle", chapter=day("2026-12-23"))
km = show("Kim Kardashian Bundle")
gb = show("Gingerbread Bundle")
assert sf["in"] == km["in"] == gb["in"] == "2026-12-23"
say(f"On {day(sf['in'])}, the Smiling Friends Bundle, with Allan Red and Charlie Dompler, for {vb(sf['final'])}, and the Kim Kardashian Bundle for {vb(km['final'])}. And the Gingerbread Bundle, with {names(outs('Gingerbread Bundle'))}, for {vb(gb['final'])}.", 0.3)

p = say("If you're grabbing any of these, use code BAD in the Item Shop. It really helps the channel.", 0.4)
S.append({"type": "code", "p": p})

kp = show("KPop Demon Hunters Bundle", ["Rumi (HUNTR/X)", "Mira (HUNTR/X)", "Zoey (HUNTR/X)"], chapter=day("2026-12-24"))
md = show("Murder Drones Bundle")
xp = show("EXTRA POINT BUNDLE")
ur = show("ULTIMATE RUSH BUNDLE")
assert kp["in"] == md["in"] == xp["in"] == ur["in"] == "2026-12-24"
say(f"On {day(kp['in'])}, Christmas Eve: the KPop Demon Hunters Bundle, with Rumi, Mira and Zoey, for {vb(kp['final'])}, listed at {vb(kp['regular'])}, and the Murder Drones Bundle for {vb(md['final'])}.")
say(f"Same day, two football bundles, EXTRA POINT and ULTIMATE RUSH, both {vb(xp['final'])}, listed at {vb(xp['regular'])}.", 0.25)
assert xp["final"] == ur["final"] and xp["regular"] == ur["regular"]
tw = show("Titan Wonderland Bundle", chapter=day("2026-12-25"))
br = show("Rugged Beast Boy & Winter Warmth Raven Bundle")
ml = show("Mikasa & Levi Bundle")
assert tw["in"] == br["in"] == ml["in"] == "2026-12-25"
say(f"On Christmas Day, Teen Titans: the Titan Wonderland Bundle, with {names(outs('Titan Wonderland Bundle'))}, for {vb(tw['final'])}, and the Rugged Beast Boy and Winter Warmth Raven Bundle for {vb(br['final'])}. Plus the Mikasa and Levi Bundle for {vb(ml['final'])}.")
bn = show("Brand New Day Bundle", ["Spider-Man (Brand New Day)", "The Punisher"], chapter=day("2026-12-26"))
hk = show("Hulk Bundle")
assert bn["in"] == hk["in"] == "2026-12-26"
say(f"On {day(bn['in'])}, next to Hogwarts, Marvel: the Brand New Day Bundle, with Spider-Man and The Punisher, for {vb(bn['final'])}, and the Hulk Bundle for {vb(hk['final'])}.")
mb = show("Madison Beer Bundle", chapter=day("2026-12-27"))
ob = show("Oberon’s Locker Bundle")
assert mb["in"] == ob["in"] == "2026-12-27"
say(f"On {day(mb['in'])}, next to Kingdom Hearts: the Madison Beer Bundle, with {len(mb['items'])} items for {vb(mb['final'])}, listed at {vb(mb['regular'])}, and Oberon's Locker, with Rex, for {vb(ob['final'])}.")
SF = ["Ryu & Chun-Li Bundle", "Cammy & Guile Bundle", "Sakura & Blanka Bundle"]
sfb = [show(n, chapter=day(LAST) if i == 0 else None) for i, n in enumerate(SF)]
assert all(e["in"] == LAST and e["final"] == sfb[0]["final"] and e["out"] == sfb[0]["out"] for e in sfb)
say(f"And today, next to Lord of the Rings, Street Fighter: Ryu and Chun-Li, Cammy and Guile, and Sakura and Blanka, three bundles at {vb(sfb[0]['final'])} each, until {day(sfb[0]['out'])}.", 0.4)

# budget picks
low = min(B[k]["final"] for k in new_b)
CHEAP = sorted(k for k in new_b if B[k]["final"] == low)
assert CHEAP == ["Manchild Bundle"] and low == 800, CHEAP
WITH = sorted((B[k]["final"], k) for k in new_b if outs(k))
assert WITH[0] == (1400, "The Red Reaver Bundle") and WITH[1] == (1500, "Bring Me To Life Bundle"), WITH[:3]
p = say(f"On a budget? The cheapest new bundle of the week was the Manchild Bundle, at {vb(low)} V-Bucks.")
S.append({"type": "title", "p": p, "chapter": "Budget picks", "kicker": "BUDGET PICKS", "lines": ["Cheapest", "with an Outfit"]})
claim(f"Manchild Bundle lowest final {low}", "Manchild Bundle", f'"final": {low}')
rr = show("The Red Reaver Bundle")
bm = show("Bring Me To Life Bundle")
say(f"The cheapest with an Outfit: The Red Reaver Bundle, with {names(outs('The Red Reaver Bundle'))}, for {vb(rr['final'])}, listed at {vb(rr['regular'])}. Then the Bring Me To Life Bundle, with {names(outs('Bring Me To Life Bundle'))}, for {vb(bm['final'])}.", 0.4)

# by the numbers
p = say("A few more numbers from the week.")
S.append({"type": "title", "p": p, "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["The week", "in numbers"]})
tot = sum(B[k]["final"] for k in new_b)
avg = round(tot / len(new_b) / 100) * 100
cnt = {d: sum(1 for k in new_b if B[k]["in"] == d) for d in sorted({B[k]["in"] for k in new_b})}
nb = max(cnt.values())
busiest = [d for d in cnt if cnt[d] == nb]
assert busiest == ["2026-12-25", LAST], (busiest, cnt)
say(f"The busiest days were Christmas Day and today, with {nb} new bundles each.")
say(f"Buying every new bundle once would cost {vb(tot)} V-Bucks. That's about {vb(avg)} a bundle on average.", 0.4)
claim(f"Busiest in-dates {busiest} ({nb} each); sum of finals {tot}", *[k for k in new_b if B[k]["in"] in busiest])
S.append({"type": "stat", "p": len(P), "big": str(len(new_b)), "label": "new bundles this week"})
say(f"Add it all up, and {len(new_b)} new bundles went live this week.", 0.4)
claim(f"{len(new_b)} bundles with an in date {FIRST}..{LAST}", *new_b)

# OGs
OGN = {o["name"]: o for o in og}
seas = lambda n: OGN[n]["introduction"].split("Season ")[1].rstrip(".")
BASE = sorted({n.split(" (")[0] for n in OGN})
assert len(BASE) == 25, BASE
p = say(f"Now, the OG check. {len(BASE)} different Chapter 1 outfits were in the shop this week.")
S.append({"type": "title", "p": p, "chapter": "OG check", "kicker": "OG CHECK", "lines": ["Chapter 1", "returns"]})
G1 = ["Ginger Gunner", "Merry Marauder", "Nog Ops", "Red-Nosed Raider", "Yuletide Ranger"]
G2 = ["Wukong", "Rex", "Cloaked Star", "Sushi Master", "Dark Bomber", "Longshot"]
G3 = ["Bendie", "Twistie", "Grimbles", "Krampus"]
G4 = ["Red-nosed Ranger", "Slushy Soldier", "Tinseltoes"]
G5 = ["Psion", "Bachii", "Bolt", "Synapse"]
G6 = ["Corrupted Voyager", "Deadfall", "PJ Pepperoni"]
assert sorted(G1 + G2 + G3 + G4 + G5 + G6) == BASE, BASE
assert [seas(n) for n in G1] == ["1"] * 5
assert [seas(n) for n in G2] == ["2", "3", "5", "5", "6", "6"]
assert [seas(n) for n in G3 + G4] == ["7"] * 7
assert [seas(n) for n in G5] == ["8", "9", "9", "9"]
assert [seas(n) for n in G6] == ["X"] * 3
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G1]})
say("Five from Chapter 1, Season 1, the holiday crew: Ginger Gunner, Merry Marauder, Nog Ops, Red-Nosed Raider and Yuletide Ranger.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G2]})
say("Wukong, from Season 2. Rex, from Season 3. Cloaked Star and Sushi Master, from Season 5. And Dark Bomber and Longshot, from Season 6.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G3]})
say("Seven from Season 7. Bendie, Twistie, Grimbles and Krampus,")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G4]})
say("plus Red-nosed Ranger, Slushy Soldier and Tinseltoes.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G5]})
say("Psion, from Season 8. Bachii, Bolt and Synapse, from Season 9.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G6]})
say("And from Season X: Corrupted Voyager, Deadfall and PJ Pepperoni.")
ALL7 = sorted(n for n, o in OGN.items() if len(o["shop_days"]) == 7)
assert ALL7 == ["Bachii", "Bolt", "Deadfall", "Synapse"], ALL7
say("Bachii, Bolt, Synapse and Deadfall were in the shop all seven days.", 0.4)
for n_, o_ in OGN.items():
    claim(f"{n_}: {o_['introduction']}", f'"name": "{n_}"', f'"introduction": "{o_["introduction"]}"', src="og.json")

# leaving today
LEAVE = sorted(k for k in new_b if B[k]["out"] == LAST)
assert LEAVE == ["EXTRA POINT BUNDLE", "Hot Air Bundle", "Special Delivery Bundle", "ULTIMATE RUSH BUNDLE"], LEAVE
p = say("Last thing: a few of this week's bundles are in the shop only until today.")
S.append({"type": "title", "p": p, "chapter": "Last day", "kicker": "LAST DAY", "lines": ["In the shop", "until Dec 28"]})
for n_ in LEAVE:
    claim(f"{n_} out {LAST}", n_, f'"out": "{LAST}"')
S.append({"type": "items", "p": len(P), "title": "Until Dec 28", "items": [it(n_) for n_ in ("Crossbar Crusher", "Scrimmage Scrapper", "Twistie", "Boxy")]})
say("Both football bundles, EXTRA POINT and ULTIMATE RUSH, the Hot Air Bundle with Twistie and Bendie, and the Special Delivery Bundle with Boxy and Boxer.", 0.4)
claim("Hot Air has Twistie and Bendie; Special Delivery has Boxy and Boxer; football bundle outfits", "Hot Air Bundle", "Twistie", "Bendie",
      "Special Delivery Bundle", "Boxy", "Boxer", "Crossbar Crusher", "Scrimmage Scrapper")

# recap
p = say("Quick recap.")
S.append({"type": "title", "p": p, "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Kingdom Hearts · Lord of the Rings", "Street Fighter · Hogwarts"]})
say(f"Priciest: Kingdom Hearts and Lord of the Rings, tied at {vb(B[KH]['final'])}, with {len(B[KH]['items'])} items each. Biggest gap: Hogwarts.")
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
yt = f"This Week's Fortnite Item Shop 🛒 Kingdom Hearts, Lord of the Rings & {len(BASE)} OGs (Dec 22 - Dec 28)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that hit the Fortnite Item Shop this week 🛒 KINGDOM HEARTS and Lord of the Rings (tied for priciest), "
                      "Celebration of Hogwarts, Street Fighter (Ryu & Chun-Li, Cammy & Guile, Sakura & Blanka), KPop Demon Hunters, Murder Drones, "
                      "Titan Wonderland, Rugged Beast Boy & Winter Warmth Raven, Mikasa & Levi, Brand New Day, Hulk, Madison Beer, Smiling Friends, "
                      f"Kim Kardashian and more, {len(new_b)} new bundles and {len(BASE)} Chapter 1 OGs, with every price.\n\nWhich bundle did you grab this week? Tell me in the comments 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteItemShop #KingdomHearts",
           "tags": ["fortnite", "fortnite item shop", "item shop this week", "kingdom hearts fortnite", "lord of the rings fortnite",
                    "street fighter fortnite", "hogwarts fortnite", "fortnite og skins"],
           "thumb": {"lines": ["THIS WEEK"], "big": "ITEM SHOP", "chip": "DEC 22 - DEC 28",
                     "chars": [featured("Sora"), featured("Gandalf the Grey")]}}, open(D + "/post.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "phrases,", len(S), "segments,", len(C), "claims,", sum(len(x["text"].split()) for x in P), "words")

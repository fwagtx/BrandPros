"""Builds brand/badroyale/video/long/2026-12-07-week-item-shop (run from repo root).

Facts: brand/badroyale/shop/archive/<day>.json (one Item Shop snapshot per reset, saved by the SHOP run) for
2026-12-01..2026-12-07 -> sources/week.json; today's shop.json; and the Chapter 1 'Introduced in' lines for the
week's outfits from Epic's cosmetics data (fortnite-api.com /v2/cosmetics/br, fetched today) -> sources/og.json.
Claims match their exact text. Outfit art comes from the same cosmetics data (pictures only, no facts).

    python3 make_week.py /path/to/cosmetics-br.json <fetched_utc>
"""
import glob
import json
import os
import sys
import urllib.request

FIRST, LAST = "2026-12-01", "2026-12-07"
D = "brand/badroyale/video/long/2026-12-07-week-item-shop"
REL = "../../badroyale/video/long/2026-12-07-week-item-shop"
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
SAY = {"Anakin Skywalker (Clone Wars)": "Anakin Skywalker", "Ahsoka Tano (Clone Wars)": "Ahsoka Tano",
       "The Mandalorian (Pen & Ink)": "The Mandalorian, Pen and Ink", "Ali-A": "Ali A", "Nick Eh 30": "Nick Eh Thirty",
       "SOUR Olivia Rodrigo": "Sour Olivia Rodrigo", "Season X": "Season Ten", "LISA": "Lisa", "VENTURE BUNDLE": "Venture Bundle",
       "PAC-MAN": "Pac-Man", " & ": " and "}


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
    m, n = {"11": "November", "12": "December"}[d[5:7]], int(d[8:])
    return f"{m} {n}{'th' if 11 <= n <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def vb(n):
    return f"{n:,}"


def until(e):
    return f"it's in the shop until {day(e['out'])}" if e["out"] > LAST else f"it was in the shop until {day(e['out'])}"


def show(name, outfits, title=None, chapter=None):
    e, m = bundle(name)
    assert all(o in [i[0] for i in e["items"]] for o in outfits), (name, outfits)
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
big = max(new_b, key=lambda k: B[k]["regular"])
most = max(new_b, key=lambda k: len(B[k]["items"]))
gap = max(new_b, key=lambda k: B[k]["regular"] - B[k]["final"])
U, IM = "Usada Pekora & Shirakami Fubuki Bundle", "Ironmouse Bundle"
assert big == most == gap == U, (big, most, gap)
tops = sorted(k for k in new_b if B[k]["final"] == max(B[x]["final"] for x in new_b))
assert tops == [IM, U], tops
assert len(new_b) == 32, len(new_b)

# ---------------- script ----------------
p = say("This is this week's Fortnite Item Shop! A brand new season, Drake, LISA, Messi, Olivia Rodrigo, The Clone Wars, and a giant new bundle today.")
say(f"Seven days of the shop, from {day(FIRST)} to {day(LAST)}, with every price, straight from Epic's own Item Shop data.")
say("Let's get into it!", 0.4)
S.append({"type": "title", "p": p, "kicker": "DEC 1 - DEC 7", "lines": ["This Week's", "Item Shop"]})
claim("Hook names are bundles with an in-date this week", "Drake Bundle", "LISA Bundle", "Messi Bundle", "Olivia Rodrigo Bundle", "The Clone Wars Bundle", U)

# 1. biggest bundle
p = say("First, the biggest new bundle of the week. It just dropped today.")
S.append({"type": "title", "p": p, "chapter": "Biggest bundle of the week", "kicker": "BIGGEST BUNDLE", "lines": ["Usada Pekora", "& Shirakami Fubuki"]})
e = show(U, ["Usada Pekora", "Shirakami Fubuki"], title=f"Pekora + Fubuki · {vb(B[U]['final'])} V-Bucks")
assert e["in"] == LAST
say(f"The Usada Pekora and Shirakami Fubuki Bundle, with {len(e['items'])} items. That's the most in any new bundle this week.")
say(f"Listed at {vb(e['regular'])} V-Bucks, it's {vb(e['final'])}. That's {vb(e['regular'] - e['final'])} under the listed price, the biggest gap of the week.")
say(f"And {until(e)}.", 0.4)
claim("Usada Pekora & Shirakami Fubuki Bundle has the highest listed price, most items and biggest gap of the week's new bundles", U)

# 2. priciest
p = say(f"At {vb(B[U]['final'])} V-Bucks, it ties for the priciest new bundle of the week with one more.")
S.append({"type": "title", "p": p, "chapter": "Priciest bundles", "kicker": "PRICIEST", "lines": ["Tied at", f"{vb(B[U]['final'])} V-Bucks"]})
e = show(IM, ["Ironmouse", "Decora Ironmouse"])
say(f"The Ironmouse Bundle, with Ironmouse and Decora Ironmouse, also {vb(e['final'])}, listed at {vb(e['regular'])}. It went live on {day(e['in'])}, and {until(e)}.", 0.4)

# 3. new season
p = say("Next, the big new names that showed up around the new season.")
S.append({"type": "title", "p": p, "chapter": "New this season", "kicker": "NEW SEASON", "lines": ["Fresh in", "the shop"]})
d1 = show("Drake Bundle", ["Drake"])
d2 = show("The Boy & Drizzy Bundle", ["The Boy", "Drizzy"])
assert d1["in"] == d2["in"] == "2026-12-05" and d1["out"] == d2["out"]
say(f"Drake arrived on {day(d1['in'])}. The Drake Bundle, for {vb(d1['final'])} V-Bucks, and The Boy and Drizzy Bundle, for {vb(d2['final'])}, listed at {vb(d2['regular'])}.")
say(f"Both are in the shop until {day(d1['out'])}, the longest of anything new this week.", 0.3)
longest = sorted(k for k in new_b if B[k]["out"] == max(B[x]["out"] for x in new_b))
assert longest == ["Drake Bundle", "The Boy & Drizzy Bundle"], longest
claim("Drake bundles have the latest out date of the week's new bundles", "Drake Bundle", "The Boy & Drizzy Bundle", '"out": "2026-12-26"')
e = show("LISA Bundle", ["LISA"])
say(f"On {day(e['in'])}, the LISA Bundle, for {vb(e['final'])}, listed at {vb(e['regular'])}, and {until(e)}.")
v = show("VENTURE BUNDLE", ["Venturion", "Ventura"], title=f"VENTURE · {vb(B['VENTURE BUNDLE']['final'])} V-Bucks")
say(f"Same day, the VENTURE BUNDLE, with Venturion and Ventura, for {vb(v['final'])}, until {day(v['out'])}.")
s = show("Snow Clan Bundle", ["Snowfoot", "Snowstrike"])
say(f"And the Snow Clan Bundle, with Snowfoot and Snowstrike, for {vb(s['final'])}, until {day(s['out'])}.", 0.4)
assert e["in"] == v["in"] == s["in"] == "2026-12-06"

p = say("If you're grabbing any of these, use code BAD in the Item Shop. It really helps the channel.", 0.4)
S.append({"type": "code", "p": p})

# 4. earlier in the week
p = say("Before the new season, the shop was packed too.")
S.append({"type": "title", "p": p, "chapter": "Earlier this week", "kicker": "EARLIER THIS WEEK", "lines": ["December 1st", "to 5th"]})
a = show("Ali-A Bundle", ["Ali-A"]); n = show("Ninja Bundle", ["Ninja"]); j = show("Jellie Bundle", ["Jellie"])
assert a["in"] == n["in"] == j["in"] == B[IM]["in"] == "2026-12-01"
say(f"On {day(a['in'])}, creators took over: Ali-A for {vb(a['final'])}, Ninja for {vb(n['final'])} and Jellie for {vb(j['final'])}, next to Ironmouse.")
m = show("Messi Bundle", ["Lionel Messi", "Streetwear Spark Messi"])
o = show("Olivia Rodrigo Bundle", ["SOUR Olivia Rodrigo", "Lover Girl Olivia Rodrigo"])
nk = show("Nick Eh 30 Bundle", ["Nick Eh 30"])
assert m["in"] == o["in"] == nk["in"] == "2026-12-02"
say(f"On {day(m['in'])}, the Messi Bundle for {vb(m['final'])}, the Olivia Rodrigo Bundle for {vb(o['final'])}, and Nick Eh 30 for {vb(nk['final'])}.")
h = show("Hoshimachi Suisei Bundle", ["Hoshimachi Suisei"])
da = show("Double Agent Pack", ["Double Agent Hush", "Double Agent Wildcard", "Chaos Double Agent"])
assert h["in"] == da["in"] == "2026-12-03"
say(f"On {day(h['in'])}, Hoshimachi Suisei for {vb(h['final'])}, and the Double Agent Pack for {vb(da['final'])}.")
cw = show("The Clone Wars Bundle", ["Anakin Skywalker (Clone Wars)", "Ahsoka Tano (Clone Wars)"])
md = show("The Mandalorian (Pen & Ink) Bundle", ["The Mandalorian (Pen & Ink)"], title=f"The Mandalorian · {vb(B['The Mandalorian (Pen & Ink) Bundle']['final'])}")
ss = show("Slim Shady Bundle", ["Rap Boy", "Slim Shady"])
assert cw["in"] == md["in"] == ss["in"] == "2026-12-04"
say(f"On {day(cw['in'])}, The Clone Wars Bundle for {vb(cw['final'])}, The Mandalorian (Pen & Ink) for {vb(md['final'])}, and the Slim Shady Bundle for {vb(ss['final'])}.")
ef = show("Edge Factor Bundle", ["Hedron", "Iso"])
al = show("Alpine Lexa & Chilly Bundle", ["Alpine Lexa", "Chilly"])
assert ef["in"] == al["in"] == "2026-12-05"
say(f"And on {day(ef['in'])}, the Edge Factor Bundle for {vb(ef['final'])}, and Alpine Lexa and Chilly for {vb(al['final'])}.", 0.3)
hh = show("Hidden Hail Bundle", ["Chillout", "Arctic Intel", "Ice Stalker", "Snow Striker"])
sn = show("Snowy Stealth Bundle", ["Chill Count", "Ice Intercept", "Hailstorm", "Snow Sniper"])
assert hh["in"] == sn["in"] == "2026-12-05" and hh["final"] == sn["final"] and len(hh["items"]) == len(sn["items"]) == 4
say(f"Same day, two winter squads: the Hidden Hail Bundle and the Snowy Stealth Bundle, four outfits each, {vb(hh['final'])} V-Bucks apiece, listed at {vb(hh['regular'])}.", 0.3)
rz = show("Rizart's Locker Bundle", ["Serenade"])
assert rz["in"] == LAST
say(f"And today, next to Pekora and Fubuki, Rizart's Locker Bundle, with Serenade, for {vb(rz['final'])}, until {day(rz['out'])}.", 0.4)

# budget picks
CHEAP = sorted((k for k in new_b if B[k]["final"] <= 1500), key=lambda k: (B[k]["final"], k))
assert CHEAP == ["Sleetskull Bundle", "Gata Grappler Bundle", "Shadow Pickaxe Pack", "Stay Prickly Bundle", "Punk is Dead Bundle"], CHEAP
p = say("On a budget? These were the cheapest new bundles of the week.")
S.append({"type": "title", "p": p, "chapter": "Budget picks", "kicker": "BUDGET PICKS", "lines": ["1,500 V-Bucks", "or less"]})
sk = show("Sleetskull Bundle", ["Sleetskull"])
say(f"The cheapest: the Sleetskull Bundle, for {vb(sk['final'])} V-Bucks, listed at {vb(sk['regular'])}.")
gg = show("Gata Grappler Bundle", ["Ágata"])
sp = show("Stay Prickly Bundle", ["Prickly Patroller"])
say(f"Then three at {vb(gg['final'])}: the Gata Grappler Bundle, the Stay Prickly Bundle with Prickly Patroller, and the Shadow Pickaxe Pack.")
assert gg["final"] == sp["final"] == B["Shadow Pickaxe Pack"]["final"]
claim("Shadow Pickaxe Pack 1200", "Shadow Pickaxe Pack", bundle("Shadow Pickaxe Pack")[1])
pd = show("Punk is Dead Bundle", ["Bonejamin"])
say(f"And the Punk is Dead Bundle, with Bonejamin, for {vb(pd['final'])}.", 0.4)

# by the numbers
p = say("A few more numbers from the week.")
S.append({"type": "title", "p": p, "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["The week", "in numbers"]})
tot = sum(B[k]["final"] for k in new_b)
avg = round(tot / len(new_b) / 100) * 100
cnt = {d: sum(1 for k in new_b if B[k]["in"] == d) for d in sorted({B[k]["in"] for k in new_b})}
nb = max(cnt.values())
busiest = [d for d in cnt if cnt[d] == nb]
assert busiest == ["2026-12-02", "2026-12-04", "2026-12-05"], (busiest, cnt)
say(f"Three days tied as the busiest: {day(busiest[0])}, {day(busiest[1])} and {day(busiest[2])}, with {nb} new bundles each.")
say(f"Buying every new bundle once would cost {vb(tot)} V-Bucks. That's about {vb(avg)} a bundle on average.", 0.4)
claim(f"Busiest in-dates {busiest} ({nb} each); sum of finals {tot}", *[k for k in new_b if B[k]["in"] in busiest])
S.append({"type": "stat", "p": len(P), "big": str(len(new_b)), "label": "new bundles this week"})
say(f"Add it all up, and {len(new_b)} new bundles went live this week.", 0.4)
claim(f"{len(new_b)} bundles with an in date {FIRST}..{LAST}", *new_b)

# 5. OGs
OGN = {o["name"]: o for o in og}
seas = lambda n: OGN[n]["introduction"].split("Season ")[1].rstrip(".")
assert len(og) == 20, sorted(OGN)
p = say(f"Now, the OG check. {len(og)} Chapter 1 outfits were in the shop this week.")
S.append({"type": "title", "p": p, "chapter": "OG check", "kicker": "OG CHECK", "lines": ["Chapter 1", "returns"]})
G1 = ["Recon Specialist", "Cuddle Team Leader", "Steelsight", "Liteshow", "Omen"]
G2 = ["Venturion", "Ventura", "Chopper", "Valkyrie"]
G3 = ["Snowfoot", "Snowstrike", "Verge", "Beastmode", "Prickly Patroller"]
G4 = ["Relay", "Branded Brawler", "Vector", "Mecha Team Leader", "Infinity", "Vulture"]
assert sorted(G1 + G2 + G3 + G4) == sorted(OGN), sorted(OGN)
assert [seas(n) for n in G1] == ["1", "2", "3", "4", "4"]
assert [seas(n) for n in G2] == ["4", "4", "5", "5"]
assert [seas(n) for n in G3] == ["7", "7", "7", "8", "8"]
assert [seas(n) for n in G4] == ["9", "9", "9", "9", "X", "X"]
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G1]})
say("Recon Specialist, from Chapter 1, Season 1. Cuddle Team Leader, from Season 2. Steelsight, from Season 3. And Liteshow and Omen, from Season 4.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G2]})
say("Venturion and Ventura, also from Season 4. Chopper and Valkyrie, from Season 5.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G3]})
say("Snowfoot, Snowstrike and Verge, from Season 7. Beastmode and Prickly Patroller, from Season 8.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G4]})
say("Relay, Branded Brawler, Vector and Mecha Team Leader, from Season 9. And from Season X, Infinity and Vulture.")
ALL7 = sorted(n for n, o in OGN.items() if len(o["shop_days"]) == 7)
assert ALL7 == ["Chopper"], ALL7
say("Only Chopper was in the shop all seven days.", 0.4)
for n_, o_ in OGN.items():
    claim(f"{n_}: {o_['introduction']}", f'"name": "{n_}"', f'"introduction": "{o_["introduction"]}"', src="og.json")

# 6. leaving today
LEAVE = sorted(k for k in new_b if B[k]["out"] == LAST)
assert set(LEAVE) == {"The Mandalorian (Pen & Ink) Bundle", "Marshall Never More Bundle", "The Clone Wars Bundle", "Slim Shady Bundle",
                      "Hidden Hail Bundle", "Snowy Stealth Bundle", "Edge Factor Bundle", "Alpine Lexa & Chilly Bundle"}, LEAVE
p = say("Last thing: a lot of this week's bundles are in the shop only until today.")
S.append({"type": "title", "p": p, "chapter": "Last day", "kicker": "LAST DAY", "lines": ["In the shop", "until Dec 7"]})
for n_ in LEAVE:
    claim(f"{n_} out {LAST}", n_, f'"out": "{LAST}"')
S.append({"type": "items", "p": len(P), "title": "Until Dec 7", "items": [it(n_) for n_ in ("Anakin Skywalker (Clone Wars)", "Slim Shady", "The Mandalorian (Pen & Ink)", "Hedron", "Alpine Lexa")]})
say("The Clone Wars, Slim Shady, The Mandalorian (Pen & Ink), Marshall Never More, Edge Factor, Alpine Lexa and Chilly, and the Hidden Hail and Snowy Stealth bundles.", 0.4)

# recap
p = say("Quick recap.")
S.append({"type": "title", "p": p, "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["Pekora & Fubuki · Drake", "LISA · Clone Wars"]})
say(f"Biggest bundle: Usada Pekora and Shirakami Fubuki, new today. Drake is here until {day(B['Drake Bundle']['out'])}.")
say(f"{len(new_b)} new bundles in seven days, and {len(og)} Chapter 1 OGs in the shop.")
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
yt = f"This Week's Fortnite Item Shop 🛒 Drake, LISA, Pekora & Fubuki, Clone Wars & {len(og)} OGs (Dec 1 - Dec 7)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that hit the Fortnite Item Shop this week 🛒 the Usada Pekora & Shirakami Fubuki Bundle, Ironmouse, Drake, LISA, "
                      "the VENTURE and Snow Clan bundles, Ali-A, Ninja, Jellie, Messi, Olivia Rodrigo, Nick Eh 30, Hoshimachi Suisei, the Double Agent Pack, "
                      "The Clone Wars, The Mandalorian (Pen & Ink), Slim Shady, Edge Factor and Alpine Lexa & Chilly, "
                      f"{len(new_b)} new bundles and {len(og)} Chapter 1 OGs, with every price.\n\nWhich bundle did you grab this week? Tell me in the comments 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteItemShop #Drake",
           "tags": ["fortnite", "fortnite item shop", "item shop this week", "drake fortnite", "lisa fortnite", "usada pekora fortnite", "clone wars fortnite", "fortnite og skins"],
           "thumb": {"lines": ["THIS WEEK"], "big": "ITEM SHOP", "chip": "DEC 1 - DEC 7",
                     "chars": [featured("Drake"), featured("Shirakami Fubuki")]}}, open(D + "/post.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "phrases,", len(S), "segments,", len(C), "claims,", sum(len(x["text"].split()) for x in P), "words")

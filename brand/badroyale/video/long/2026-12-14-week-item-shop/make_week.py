"""Builds brand/badroyale/video/long/2026-12-14-week-item-shop (run from repo root).

Facts: brand/badroyale/shop/archive/<day>.json (one Item Shop snapshot per reset, saved by the SHOP run) for
2026-12-08..2026-12-14 -> sources/week.json; today's shop.json; and the Chapter 1 'Introduced in' lines for the
week's outfits from Epic's cosmetics data (fortnite-api.com /v2/cosmetics/br, fetched today) -> sources/og.json.
Claims match their exact text. Outfit art comes from the same cosmetics data (pictures only, no facts).
The Shredder Pack is the same five items at the same price as the Shredder Bundle, so it is counted once.

    python3 make_week.py /path/to/cosmetics-br.json <fetched_utc>
"""
import glob
import json
import os
import sys
import urllib.request

FIRST, LAST = "2026-12-08", "2026-12-14"
D = "brand/badroyale/video/long/2026-12-14-week-item-shop"
REL = "../../badroyale/video/long/2026-12-14-week-item-shop"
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
SAY = {" & ": " and ", "SypherPK": "Sypher P K", "AMP KAI": "Amp Kai", "TMNT": "Teenage Mutant Ninja Turtles", "BLEACH": "Bleach",
       "Shang-Chi": "Shang Chi", "PRINCESS FELICITY BUNDLE": "Princess Felicity Bundle", "Season X": "Season Ten",
       "Yee-Haw!": "Yee-Haw", "Dakotaz's": "Dakotaz's", "Mrs.": "Missus", "Mr.": "Mister"}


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
    if e["out"] > LAST:
        return f"it's in the shop until {day(e['out'])}"
    if e["out"] == LAST:
        return "today is its last day"
    return f"it was in the shop until {day(e['out'])}"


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


sig = lambda k: (B[k]["final"], tuple(sorted(i[0] for i in B[k]["items"])))
assert sig("Shredder Pack") == sig("Shredder Bundle")
new_b = sorted(k for k, v in B.items() if FIRST <= v["in"] <= LAST and k.lower().endswith(("bundle", "pack")) and k != "Shredder Pack")
G = "Gonna Have Myself A Time Bundle"
big = max(new_b, key=lambda k: B[k]["regular"])
most = max(new_b, key=lambda k: len(B[k]["items"]))
gap = max(new_b, key=lambda k: B[k]["regular"] - B[k]["final"])
assert big == most == gap == G, (big, most, gap)
tops = sorted(k for k in new_b if B[k]["final"] == max(B[x]["final"] for x in new_b))
assert tops == ["BLEACH Bundle", G, "Ice and Fire Bundle", "Kung Fu Panda Bundle"], tops
assert len(new_b) == 47, len(new_b)
longest = sorted(k for k in new_b if B[k]["out"] == max(B[x]["out"] for x in new_b))
assert longest == ["Post Malone Bundle"], longest

# ---------------- script ----------------
p = say("This is this week's Fortnite Item Shop! South Park, Kung Fu Panda, the Ninja Turtles, Bleach, Master Chief, Post Malone, and The Simpsons today.")
say(f"Seven days of the shop, from {day(FIRST)} to {day(LAST)}, with every price, straight from Epic's own Item Shop data.")
say("Let's get into it!", 0.4)
S.append({"type": "title", "p": p, "kicker": "DEC 8 - DEC 14", "lines": ["This Week's", "Item Shop"]})
claim("Hook names are bundles with an in-date this week", G, "Kung Fu Panda Bundle", "TMNT Bundle", "BLEACH Bundle", "Master Chief Bundle",
      "Post Malone Bundle", "Bart & Lisa Simpson Bundle")

# 1. biggest bundle
p = say("First, the biggest new bundle of the week.")
S.append({"type": "title", "p": p, "chapter": "Biggest bundle of the week", "kicker": "BIGGEST BUNDLE", "lines": ["Gonna Have", "Myself A Time"]})
e = show(G, ["Eric Cartman", "Butters Stotch", "Kenny McCormick", "Kyle Broflovski"], title=f"South Park · {vb(B[G]['final'])} V-Bucks")
say(f"The Gonna Have Myself A Time Bundle, with Eric Cartman, Butters Stotch, Kenny McCormick and Kyle Broflovski. {len(e['items'])} items, the most in any new bundle this week.")
say(f"Listed at {vb(e['regular'])} V-Bucks, it's {vb(e['final'])}. That's {vb(e['regular'] - e['final'])} under the listed price, the biggest gap of the week.")
say(f"It went live on {day(e['in'])}, and it was in the shop until {day(e['out'])}.", 0.4)
claim("Gonna Have Myself A Time Bundle has the highest listed price, most items and biggest gap of the week's new bundles", G)

# 2. priciest
p = say(f"At {vb(B[G]['final'])} V-Bucks, it ties for the priciest new bundle of the week with three more.")
S.append({"type": "title", "p": p, "chapter": "Priciest bundles", "kicker": "PRICIEST", "lines": ["Four-way tie at", f"{vb(B[G]['final'])} V-Bucks"]})
ic = show("Ice and Fire Bundle", ["Daenerys Targaryen", "Jon Snow", "Night King"])
say(f"The Ice and Fire Bundle, with Daenerys Targaryen, Jon Snow and the Night King, listed at {vb(ic['regular'])}. It went live on {day(ic['in'])}, and it was in the shop until {day(ic['out'])}.")
bl = show("BLEACH Bundle", ["Ichigo Kurosaki", "Rukia Kuchiki", "Orihime Inoue", "Uryu Ishida"])
say(f"The BLEACH Bundle, with Ichigo, Rukia, Orihime and Uryu, listed at {vb(bl['regular'])}. It dropped on {day(bl['in'])}, and {until(bl)}.")
kf = show("Kung Fu Panda Bundle", ["Po", "Master Tigress", "Tai Lung"])
say(f"And the Kung Fu Panda Bundle, with Po, Master Tigress and Tai Lung, listed at {vb(kf['regular'])}. It dropped on {day(kf['in'])}, and {until(kf)}.", 0.4)

# 3. day by day
p = say("Now the rest of the big ones, day by day.")
S.append({"type": "title", "p": p, "chapter": "Day by day", "kicker": "DAY BY DAY", "lines": ["The week's", "big drops"]})
inc = show("The Incredible Bundle", ["Mr. Incredible", "Mrs. Incredible", "Frozone"])
sy = show("SypherPK Bundle", ["SypherPK"])
assert inc["in"] == sy["in"] == "2026-12-08"
say(f"On {day(inc['in'])}, The Incredible Bundle with Mr. Incredible, Mrs. Incredible and Frozone, for {vb(inc['final'])}, listed at {vb(inc['regular'])}. And the SypherPK Bundle, for {vb(sy['final'])}.")
kc = show("Kai Cenat Bundle", ["Kai Cenat", "AMP KAI"])
assert kc["in"] == "2026-12-09"
say(f"On {day(kc['in'])}, next to Ice and Fire, the Kai Cenat Bundle, with Kai Cenat and AMP KAI, for {vb(kc['final'])}, listed at {vb(kc['regular'])}.")
mc = show("Master Chief Bundle", ["Master Chief"])
assert mc["in"] == "2026-12-10" and mc["out"] == LAST
say(f"On {day(mc['in'])}, the Master Chief Bundle, for {vb(mc['final'])}, listed at {vb(mc['regular'])}. Today is its last day.")
pm = show("Post Malone Bundle", ["Post Malone", "Young Stoney"])
assert pm["in"] == "2026-12-11"
say(f"On {day(pm['in'])}, the Post Malone Bundle, with Post Malone and Young Stoney, for {vb(pm['final'])}, listed at {vb(pm['regular'])}.")
say(f"It's in the shop until {day(pm['out'])}, the longest of anything new this week.", 0.25)
claim("Post Malone Bundle has the latest out date of the week's new bundles", "Post Malone Bundle", f'"out": "{pm["out"]}"')
mg = show("Mongraal Bundle", ["Mongraal", "Elite Mongraal"])
bg = show("Bugha Bundle", ["Bugha"])
sc = show("Shang-Chi Bundle", ["Shang-Chi"])
assert mg["in"] == bg["in"] == sc["in"] == "2026-12-11"
say(f"Same day, Mongraal for {vb(mg['final'])}, Bugha for {vb(bg['final'])}, and Shang-Chi for {vb(sc['final'])}. Shang-Chi's last day is today too.", 0.3)

p = say("If you're grabbing any of these, use code BAD in the Item Shop. It really helps the channel.", 0.4)
S.append({"type": "code", "p": p})

tm = show("TMNT Bundle", ["Leonardo", "Michelangelo", "Donatello", "Raphael"], chapter=day("2026-12-12"))
tf = show("Turtle Foes Bundle", ["Krang's Android", "Bebop", "Rocksteady"])
sh = show("Shredder Bundle", ["Shredder", "Super Shredder"])
ap = show("April O'Neil Bundle", ["April O'Neil"])
cj = show("Casey Jones Bundle", ["Casey Jones"])
assert tm["in"] == tf["in"] == sh["in"] == ap["in"] == cj["in"] == "2026-12-12"
say(f"{day(tm['in'])} was Ninja Turtles day. The TMNT Bundle, with all four turtles, for {vb(tm['final'])}, listed at {vb(tm['regular'])}.")
say(f"The Turtle Foes Bundle, with Krang's Android, Bebop and Rocksteady, for {vb(tf['final'])}, listed at {vb(tf['regular'])}. The Shredder Bundle for {vb(sh['final'])}, April O'Neil for {vb(ap['final'])} and Casey Jones for {vb(cj['final'])}.")
say(f"All five are in the shop until {day(tm['out'])}.", 0.25)
assert tm["out"] == tf["out"] == sh["out"] == ap["out"] == cj["out"]
yo = show("Yoruichi Shihoin & Kisuke Urahara Bundle", ["Yoruichi Shihoin", "Kisuke Urahara"], title=f"Yoruichi + Kisuke · {vb(B['Yoruichi Shihoin & Kisuke Urahara Bundle']['final'])}")
assert yo["in"] == "2026-12-12"
say(f"Same day, next to the BLEACH Bundle, Yoruichi Shihoin and Kisuke Urahara, for {vb(yo['final'])}.", 0.3)
SIMP = ["Bart & Lisa Simpson Bundle", "Tighty Whities Homer & Plopper Bundle", "Cleveland Brown Bundle"]
bs = show("Bart & Lisa Simpson Bundle", ["Bart Simpson", "Lisa Simpson"], chapter=day(LAST))
hp = show("Tighty Whities Homer & Plopper Bundle", ["Tighty Whities Homer"], title=f"Homer & Plopper · {vb(B['Tighty Whities Homer & Plopper Bundle']['final'])}")
cb = show("Cleveland Brown Bundle", ["Cleveland Brown"])
assert bs["in"] == hp["in"] == cb["in"] == LAST
say(f"And today, {day(LAST)}: the Bart and Lisa Simpson Bundle for {vb(bs['final'])}, listed at {vb(bs['regular'])}, the Tighty Whities Homer and Plopper Bundle for {vb(hp['final'])}, and Cleveland Brown for {vb(cb['final'])}.")
tg = show("Typical Gamer Bundle", ["Typical Gamer", "Redway Ruby"])
lf = show("Loserfruit Bundle", ["Loserfruit"])
ws = show("Winter Ski Bundle", ["Mogul Master", "Alpine Ace"])
assert tg["in"] == lf["in"] == ws["in"] == LAST
say(f"Plus Typical Gamer for {vb(tg['final'])}, Loserfruit for {vb(lf['final'])}, and the Winter Ski Bundle, with Mogul Master and Alpine Ace, for {vb(ws['final'])}.", 0.4)

# budget picks
CHEAP = sorted((k for k in new_b if B[k]["final"] <= 1100), key=lambda k: (B[k]["final"], k))
assert CHEAP == ["Kliff's Sword & Shield Bundle", "Frozen Gear Bundle", "Froststorm Bomber Bundle", "Snowcarver Bundle", "Wolves Bundle"], CHEAP
p = say("On a budget? These were the cheapest new bundles of the week.")
S.append({"type": "title", "p": p, "chapter": "Budget picks", "kicker": "BUDGET PICKS", "lines": ["1,100 V-Bucks", "or less"]})
k_, km = bundle("Kliff's Sword & Shield Bundle")
f_, fm = bundle("Frozen Gear Bundle")
say(f"The cheapest: Kliff's Sword and Shield Bundle, for {vb(k_['final'])} V-Bucks, listed at {vb(k_['regular'])}. Then the Frozen Gear Bundle, for {vb(f_['final'])}, listed at {vb(f_['regular'])}.")
claim("Kliff's 600/800, Frozen Gear 1000/2400", "Kliff's Sword & Shield Bundle", km, "Frozen Gear Bundle", fm)
fb = show("Froststorm Bomber Bundle", ["Froststorm Bomber"])
sn = show("Snowcarver Bundle", ["Snowcarver"])
wo = show("Wolves Bundle", ["Moon Punk Ione"])
assert fb["final"] == sn["final"] == wo["final"] == 1100
say(f"With an outfit, three at {vb(fb['final'])}: the Froststorm Bomber Bundle, the Snowcarver Bundle, and the Wolves Bundle with Moon Punk Ione.", 0.4)

# by the numbers
p = say("A few more numbers from the week.")
S.append({"type": "title", "p": p, "chapter": "By the numbers", "kicker": "BY THE NUMBERS", "lines": ["The week", "in numbers"]})
tot = sum(B[k]["final"] for k in new_b)
avg = round(tot / len(new_b) / 100) * 100
cnt = {d: sum(1 for k in new_b if B[k]["in"] == d) for d in sorted({B[k]["in"] for k in new_b})}
nb = max(cnt.values())
busiest = [d for d in cnt if cnt[d] == nb]
assert busiest == ["2026-12-12"], (busiest, cnt)
say(f"The busiest day was {day(busiest[0])}, with {nb} new bundles.")
say(f"Buying every new bundle once would cost {vb(tot)} V-Bucks. That's about {vb(avg)} a bundle on average.", 0.4)
claim(f"Busiest in-date {busiest} ({nb}); sum of finals {tot}", *[k for k in new_b if B[k]["in"] in busiest])
S.append({"type": "stat", "p": len(P), "big": str(len(new_b)), "label": "new bundles this week"})
say(f"Add it all up, and {len(new_b)} new bundles went live this week.", 0.4)
claim(f"{len(new_b)} bundles with an in date {FIRST}..{LAST} (Shredder Pack = Shredder Bundle, counted once)", *new_b)

# 5. OGs
OGN = {o["name"]: o for o in og}
seas = lambda n: OGN[n]["introduction"].split("Season ")[1].rstrip(".")
BASE = sorted({n.split(" (")[0] for n in OGN})
assert len(BASE) == 21, BASE
VAR = sorted(n for n in OGN if n.startswith("Alpine Ace ("))
assert len(VAR) == 6 and len([n for n in OGN if n.startswith("Mogul Master (")]) == 6
p = say(f"Now, the OG check. {len(BASE)} different Chapter 1 outfits were in the shop this week.")
S.append({"type": "title", "p": p, "chapter": "OG check", "kicker": "OG CHECK", "lines": ["Chapter 1", "returns"]})
G1 = ["Renegade", "Red Knight", "Alpine Ace", "Mogul Master", "Scarlet Defender"]
G2 = ["Steelsight", "Venturion", "Ventura", "Maverick", "Field Surgeon"]
G3 = ["Triage Trooper", "Deadfire", "Yee-Haw!", "Snowfoot", "Lace", "Snowstrike"]
G4 = ["Dream", "Branded Brawler", "Bigfoot", "Infinity", "Payback"]
assert sorted(G1 + G2 + G3 + G4) == BASE, BASE
assert [seas(n) for n in G1] == ["1", "1", "2", "2", "3"]
assert [seas(n) for n in G2] == ["3", "4", "4", "5", "5"]
assert [seas(n) for n in G3] == ["5", "6", "6", "7", "7", "7"]
assert [seas(n) for n in G4] == ["8", "9", "9", "X", "X"]
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G1]})
say("Renegade and Red Knight, from Chapter 1, Season 1. Alpine Ace and Mogul Master, from Season 2, each with six country styles in the shop today. And Scarlet Defender, from Season 3.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G2]})
say("Steelsight, also from Season 3. Venturion and Ventura, from Season 4. Maverick and Field Surgeon, from Season 5.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G3]})
say("Triage Trooper, also from Season 5. Deadfire and Yee-Haw!, from Season 6. Snowfoot, Lace and Snowstrike, from Season 7.")
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G4]})
say("Dream, from Season 8. Branded Brawler and Bigfoot, from Season 9. And from Season X, Infinity and Payback.")
ALL7 = sorted(n for n, o in OGN.items() if len(o["shop_days"]) == 7)
assert ALL7 == ["Lace", "Red Knight", "Renegade"], ALL7
assert all(OGN[n]["shop_days"] == [LAST] for n in VAR)
say("Renegade, Red Knight and Lace were in the shop all seven days.", 0.4)
for n_, o_ in OGN.items():
    claim(f"{n_}: {o_['introduction']}", f'"name": "{n_}"', f'"introduction": "{o_["introduction"]}"', src="og.json")

# 6. leaving today
LEAVE = sorted(k for k in new_b if B[k]["out"] == LAST)
assert LEAVE == ["Hollow Knight Bundle", "Kliff's Sword & Shield Bundle", "Master Chief Bundle", "River Guard Bundle", "Shang-Chi Bundle"], LEAVE
p = say("Last thing: a few of this week's bundles are in the shop only until today.")
S.append({"type": "title", "p": p, "chapter": "Last day", "kicker": "LAST DAY", "lines": ["In the shop", "until Dec 14"]})
for n_ in LEAVE:
    claim(f"{n_} out {LAST}", n_, f'"out": "{LAST}"')
S.append({"type": "items", "p": len(P), "title": "Until Dec 14", "items": [it(n_) for n_ in ("Master Chief", "Shang-Chi", "Takumi of the Tides")]})
say("Master Chief, Shang-Chi, the River Guard Bundle with Takumi of the Tides, the Hollow Knight Bundle, and Kliff's Sword and Shield Bundle.", 0.4)

# recap
p = say("Quick recap.")
S.append({"type": "title", "p": p, "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["South Park · Kung Fu Panda", "Ninja Turtles · Simpsons"]})
say(f"Biggest bundle: Gonna Have Myself A Time, with {len(B[G]['items'])} items. Post Malone is here until {day(B['Post Malone Bundle']['out'])}, and Kung Fu Panda until {day(B['Kung Fu Panda Bundle']['out'])}.")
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
yt = f"This Week's Fortnite Item Shop 🛒 South Park, Kung Fu Panda, TMNT, Simpsons & {len(BASE)} OGs (Dec 8 - Dec 14)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that hit the Fortnite Item Shop this week 🛒 South Park (Gonna Have Myself A Time), Ice and Fire, BLEACH, "
                      "Kung Fu Panda, The Incredible, SypherPK, Kai Cenat, Master Chief, Post Malone, Mongraal, Bugha, Shang-Chi, "
                      "the Ninja Turtles (TMNT, Turtle Foes, Shredder, April O'Neil, Casey Jones), Yoruichi & Kisuke, "
                      "The Simpsons (Bart & Lisa, Tighty Whities Homer & Plopper), Cleveland Brown, Typical Gamer and Loserfruit, "
                      f"{len(new_b)} new bundles and {len(BASE)} Chapter 1 OGs, with every price.\n\nWhich bundle did you grab this week? Tell me in the comments 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteItemShop #KungFuPanda",
           "tags": ["fortnite", "fortnite item shop", "item shop this week", "south park fortnite", "kung fu panda fortnite", "tmnt fortnite",
                    "simpsons fortnite", "fortnite og skins"],
           "thumb": {"lines": ["THIS WEEK"], "big": "ITEM SHOP", "chip": "DEC 8 - DEC 14",
                     "chars": [featured("Po"), featured("Eric Cartman")]}}, open(D + "/post.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "phrases,", len(S), "segments,", len(C), "claims,", sum(len(x["text"].split()) for x in P), "words")

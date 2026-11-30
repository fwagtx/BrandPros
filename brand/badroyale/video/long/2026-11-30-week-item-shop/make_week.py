"""Builds brand/badroyale/video/long/2026-11-30-week-item-shop (run from repo root).

Facts: brand/badroyale/shop/archive/<day>.json (one Item Shop snapshot per reset, saved by the SHOP run) for
2026-11-24..2026-11-30 -> sources/week.json; today's shop.json; and the Chapter 1 'Introduced in' lines for the
week's outfits from Epic's cosmetics data (fortnite-api.com /v2/cosmetics/br, fetched today) -> sources/og.json.
Claims match their exact text. Outfit art comes from the same cosmetics data (pictures only, no facts).

    python3 make_week.py /path/to/cosmetics-br.json <fetched_utc>
"""
import glob
import json
import os
import sys
import urllib.request

FIRST, LAST = "2026-11-24", "2026-11-30"
D = "brand/badroyale/video/long/2026-11-30-week-item-shop"
REL = "../../badroyale/video/long/2026-11-30-week-item-shop"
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
SAY = {"Joker (P5R)": "Joker", "Panther (P5R)": "Panther", "Death (Puss in Boots)": "Death", "GM08": "G M zero eight", "TB3": "T B three",
       "KizunaAI": "Kizuna A I", "Solo Leveling:ARISE": "Solo Leveling Arise", "Doki Doki Literature Club!": "Doki Doki Literature Club",
       "Cha Hae-In": "Cha Hae In", "Season X": "Season Ten", "MrSavage": "Mister Savage", "TheGrefg": "The Grefg", " & ": " and "}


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
top = max(new_b, key=lambda k: B[k]["final"])
assert big == most == gap == "One-Punch Man Bundle", (big, most, gap)
assert top == "Solo Leveling:ARISE Bundle", top
assert len([k for k in new_b if B[k]["final"] == B[top]["final"]]) == 1

# ---------------- script ----------------
p = say("This is this week's Fortnite Item Shop! One-Punch Man, Solo Leveling, Persona 5, a whole week of WWE, and Black Clover today.")
say(f"Seven days of the shop, from {day(FIRST)} to {day(LAST)}, with every price, straight from Epic's own Item Shop data.")
say("Let's get into it!", 0.4)
S.append({"type": "title", "p": p, "kicker": "NOV 24 - NOV 30", "lines": ["This Week's", "Item Shop"]})

# 1. biggest bundle
p = say("First, the biggest new bundle of the week.")
S.append({"type": "title", "p": p, "chapter": "Biggest bundle of the week", "kicker": "BIGGEST BUNDLE", "lines": ["One-Punch Man"]})
e = show("One-Punch Man Bundle", ["Saitama", "Genos", "Terrible Tornado"])
say(f"The One-Punch Man Bundle! Saitama, Genos and Terrible Tornado, with {len(e['items'])} items in total. That's the most in any new bundle this week.")
say(f"Listed at {vb(e['regular'])} V-Bucks, it was {vb(e['final'])}. That's {vb(e['regular'] - e['final'])} under the listed price, the biggest gap of the week.")
g, gm = bundle("Genos")
say(f"Genos was also sold on his own for {vb(g['final'])}.")
claim(f"Genos entry {g['final']}", "Genos", gm)
say(f"It went live on {day(e['in'])}, and it was in the shop until {day(e['out'])}.", 0.4)
claim("One-Punch Man Bundle has the highest listed price, most items and biggest gap of the week's new bundles", "One-Punch Man Bundle")

# 2. priciest
p = say("The priciest new bundle, though, was a different one.")
S.append({"type": "title", "p": p, "chapter": "Priciest bundle", "kicker": "PRICIEST", "lines": ["Solo Leveling"]})
e = show("Solo Leveling:ARISE Bundle", ["Sung Jinwoo", "Blood-Red Commander Igris", "Cha Hae-In"], title=f"Solo Leveling · {vb(B['Solo Leveling:ARISE Bundle']['final'])}")
say(f"The Solo Leveling:ARISE Bundle, with Sung Jinwoo, Blood-Red Commander Igris and Cha Hae-In, for {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}.")
ch, chm = bundle("Cha Hae-In")
claim(f"Cha Hae-In entry {ch['final']}", "Cha Hae-In", chm)
say(f"Cha Hae-In is also sold on her own, for {vb(ch['final'])}. It went live on {day(e['in'])}, and {until(e)}.", 0.4)

# 3. new this week, day by day
p = say("Now, the rest of the new stuff, day by day.")
S.append({"type": "title", "p": p, "chapter": "New this week", "kicker": "NEW THIS WEEK", "lines": ["Fresh in", "the shop"]})
e = show("Persona 5 Royal Bundle", ["Joker (P5R)", "Panther (P5R)"], title=f"Persona 5 Royal · {vb(B['Persona 5 Royal Bundle']['final'])}")
say(f"On {day(e['in'])}, the Persona 5 Royal Bundle, with Joker and Panther. {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}, and {until(e)}.")
e = show("Amazing Digital Circus Bundle", ["Pomni", "Jax"], title=f"Digital Circus · {vb(B['Amazing Digital Circus Bundle']['final'])}")
say(f"Same day, the Amazing Digital Circus Bundle, with Pomni and Jax, for {vb(e['final'])}.")
e = show("Addison Rae Bundle", ["Addison Rae", "Famous Addison Rae"])
say(f"And the Addison Rae Bundle, for {vb(e['final'])}, listed at {vb(e['regular'])}. Both of those were in the shop until {day(e['out'])}.", 0.4)
assert B["Amazing Digital Circus Bundle"]["out"] == e["out"]
e = show("KizunaAI Bundle", ["KizunaAI", "Jersey KizunaAI"])
say(f"On {day(e['in'])}, the KizunaAI Bundle, with KizunaAI and Jersey KizunaAI, for {vb(e['final'])} V-Bucks, until {day(e['out'])}.", 0.4)
e = show("Puss in Boots Bundle", ["Death (Puss in Boots)"], title=f"Puss in Boots · {vb(B['Puss in Boots Bundle']['final'])}")
say(f"On {day(e['in'])}, the Puss in Boots Bundle, with Death, for {vb(e['final'])}, listed at {vb(e['regular'])}. And {until(e)}.")
e = show("Black Ice Legends Pack", ["Icebound Midas", "Permafrost Raider", "Ice Crystal"])
say(f"Same day, the Black Ice Legends Pack, with Icebound Midas, Permafrost Raider and Ice Crystal, for {vb(e['final'])}, listed at {vb(e['regular'])}.", 0.4)
e = show("Daft Punk Bundle", ["GM08", "TB3"])
say(f"On {day(e['in'])}, the Daft Punk Bundle, with GM08 and TB3, for {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}. And {until(e)}.")
e = show("Doki Doki Literature Club! Bundle", ["Yuri", "Sayori", "Natsuki"], title=f"Doki Doki · {vb(B['Doki Doki Literature Club! Bundle']['final'])}")
say(f"Same day, the Doki Doki Literature Club! Bundle, with Yuri, Sayori and Natsuki, for {vb(e['final'])}, until {day(e['out'])}.", 0.4)

p = say("If you're grabbing any of these, use code BAD in the Item Shop. It really helps the channel.", 0.4)
S.append({"type": "code", "p": p})

e = show("Scott Pilgrim Bundle", ["Scott Pilgrim", "Ramona Flowers"])
say(f"On {day(e['in'])}, the Scott Pilgrim Bundle, with Scott Pilgrim and Ramona Flowers, for {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}.")
say(f"That one is in the shop until {day(e['out'])}, the longest of any new bundle this week.", 0.4)
longest = max(new_b, key=lambda k: B[k]["out"])
assert longest == "Scott Pilgrim Bundle" and len([k for k in new_b if B[k]["out"] == B[longest]["out"]]) == 1, longest
claim("Scott Pilgrim Bundle has the latest out date of the week's new bundles", "Scott Pilgrim Bundle", '"out": "2026-12-08"')

# 4. WWE
p = say("It was also a huge week for WWE.")
S.append({"type": "title", "p": p, "chapter": "WWE week", "kicker": "WWE WEEK", "lines": ["Five WWE", "bundles"]})
WWE = ["Becky Lynch & Bianca Belair Bundle", "John Cena Bundle", "Undertaker & Cody Rhodes Bundle", "Stone Cold Steve Austin Bundle", "Liv Morgan Bundle"]
e = show(WWE[0], ["Becky Lynch", "Bianca Belair"])
j = show(WWE[1], ["John Cena"])
say(f"On {day(e['in'])}, Becky Lynch and Bianca Belair, for {vb(e['final'])} V-Bucks, and the John Cena Bundle, for {vb(j['final'])}. Both were in the shop until {day(e['out'])}.", 0.3)
assert e["in"] == j["in"] and e["out"] == j["out"]
u = show(WWE[2], ["Undertaker", "Cody Rhodes"])
say(f"Then on {day(u['in'])}, three more. Undertaker and Cody Rhodes, for {vb(u['final'])}, listed at {vb(u['regular'])}.")
s_ = show(WWE[3], ["Stone Cold Steve Austin"])
l_ = show(WWE[4], ["Liv Morgan"])
say(f"Stone Cold Steve Austin, for {vb(s_['final'])}, and Liv Morgan, for {vb(l_['final'])}.")
say(f"All three are in the shop until {day(u['out'])}.", 0.4)
assert u["in"] == s_["in"] == l_["in"] and u["out"] == s_["out"] == l_["out"]

# 5. creators
p = say("Creators got their bundles too.")
S.append({"type": "title", "p": p, "chapter": "Creator bundles", "kicker": "CREATORS", "lines": ["Creator", "bundles"]})
e = show("MrSavage Bundle", ["MrSavage", "Savage Siren"])
t = show("TheGrefg Bundle", ["TheGrefg"])
say(f"On {day(e['in'])}, the MrSavage Bundle, for {vb(e['final'])} V-Bucks, and the TheGrefg Bundle, for {vb(t['final'])}.")
assert e["in"] == t["in"]
c_ = show("Clix Bundle", ["Clix", "Sparx"])
say(f"And on {day(c_['in'])}, the Clix Bundle, with Clix and Sparx, for {vb(c_['final'])}.", 0.4)

# 6. new today
p = say("And today's shop brought another batch.")
S.append({"type": "title", "p": p, "chapter": "New today", "kicker": "NEW TODAY", "lines": ["Fresh this", "morning"]})
e = show("Black Clover Bundle", ["Asta", "Noelle", "Yuno"])
assert e["in"] == LAST
say(f"The Black Clover Bundle, with Asta, Noelle and Yuno. {vb(e['final'])} V-Bucks, listed at {vb(e['regular'])}, and {until(e)}.")
pg, pgm = bundle("Platinum Gaga")
assert pg["in"] == LAST
S.append({"type": "items", "p": len(P), "title": f"Platinum Gaga · {vb(pg['final'])} V-Bucks", "items": [it("Platinum Gaga")]})
claim(f"Platinum Gaga entry {pg['final']}", "Platinum Gaga", pgm)
say(f"Platinum Gaga, for {vb(pg['final'])}, until {day(pg['out'])}.")
bc, bcm = bundle("Big Chuggus Bundle")
assert bc["in"] == LAST
S.append({"type": "items", "p": len(P), "title": f"Big Chuggus · {vb(bc['final'])} V-Bucks", "items": [it("Big Chuggus")]})
claim(f"Big Chuggus Bundle {bc['final']} out {bc['out']}", "Big Chuggus Bundle", bcm, "Big Chuggus")
say(f"And the Big Chuggus Bundle, for {vb(bc['final'])}, but only until {day(bc['out'])}.", 0.4)
S.append({"type": "stat", "p": len(P), "big": str(len(new_b)), "label": "new bundles this week"})
say(f"Add it all up, and {len(new_b)} new bundles went live this week.", 0.4)
claim(f"{len(new_b)} bundles with an in date {FIRST}..{LAST}", *new_b)

# 7. OGs
OGN = {o["name"]: o for o in og}
seas = lambda n: OGN[n]["introduction"].split("Season ")[1].rstrip(".")
p = say(f"Now, the OG check. {len(og)} Chapter 1 outfits were in the shop this week.")
S.append({"type": "title", "p": p, "chapter": "OG check", "kicker": "OG CHECK", "lines": ["Chapter 1", "returns"]})
G1 = ["Assault Trooper", "Absolute Zero", "Arctic Assassin", "Sky Stalker"]
G2 = ["Heidi", "Ludwig", "Striped Soldier", "Whistle Warrior", "The Ice Queen"]
G3 = ["Guild", "Hayseed", "Sunflower", "Doggo", "Velocity"]
G4 = ["Desert Dominator", "Mecha Team Leader", "Catastrophe", "Snakepit"]
assert sorted(G1 + G2 + G3 + G4) == sorted(OGN), sorted(OGN)
for n in G1[:3]:
    assert seas(n) == "1", n
assert seas("Sky Stalker") == "4"
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G1]})
say("From Chapter 1, Season 1, Assault Trooper, Absolute Zero and Arctic Assassin. And Sky Stalker, from Season 4.")
for n in G2[:4]:
    assert seas(n) == "6", n
assert seas("The Ice Queen") == "7"
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G2]})
say("Heidi, Ludwig, Striped Soldier and Whistle Warrior, from Season 6. And The Ice Queen, from Season 7.")
for n in G3[:3]:
    assert seas(n) == "8", n
for n in G3[3:] + G4[:2]:
    assert seas(n) == "9", n
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G3]})
say("Guild, Hayseed and Sunflower, from Season 8. Doggo and Velocity, from Season 9.")
for n in G4[2:]:
    assert seas(n) == "X", n
S.append({"type": "items", "p": len(P), "title": "Chapter 1 OGs this week", "items": [it(n) for n in G4]})
say("Desert Dominator and Mecha Team Leader, also from Season 9. And from Season X, Catastrophe and Snakepit.")
ALL7 = sorted(n for n, o in OGN.items() if len(o["shop_days"]) == 7)
assert ALL7 == ["Assault Trooper", "Hayseed", "Heidi", "Ludwig", "Snakepit", "Sunflower"], ALL7
say("Assault Trooper, Heidi, Ludwig, Hayseed, Sunflower and Snakepit were in the shop all seven days.", 0.4)
for n, o in OGN.items():
    claim(f"{n}: {o['introduction']}", f'"name": "{n}"', f'"introduction": "{o["introduction"]}"', src="og.json")

# 8. leaving soon
p = say("Last thing: a lot is leaving soon.")
LEAVE = sorted(k for k in new_b if B[k]["out"] == "2026-12-01")
assert set(LEAVE) == {"Daft Punk Bundle", "Undertaker & Cody Rhodes Bundle", "Stone Cold Steve Austin Bundle", "Liv Morgan Bundle",
                      "Big Chuggus Bundle", "Fae Ballet Bundle"}, LEAVE
S.append({"type": "title", "p": p, "chapter": "Leaving soon", "kicker": "LEAVING SOON", "lines": ["In the shop", "until Dec 1"]})
for n in LEAVE:
    claim(f"{n} out 2026-12-01", n, '"out": "2026-12-01"')
fb = show("Fae Ballet Bundle", ["Snowdancer"], title="Until Dec 1")
S[-1]["items"] = [it(n) for n in ("GM08", "Undertaker", "Stone Cold Steve Austin", "Liv Morgan", "Snowdancer")]
say("Daft Punk, Undertaker and Cody Rhodes, Stone Cold Steve Austin, Liv Morgan, Big Chuggus and the Fae Ballet Bundle are all in the shop until December 1st.", 0.4)

# recap
p = say("Quick recap.")
S.append({"type": "title", "p": p, "chapter": "Recap", "kicker": "QUICK RECAP", "lines": ["One-Punch Man · Solo Leveling", "WWE · Black Clover"]})
say(f"Biggest bundle: One-Punch Man. Priciest: Solo Leveling, in the shop until {day(B['Solo Leveling:ARISE Bundle']['out'])}.")
say(f"New today: Black Clover. {len(new_b)} new bundles in seven days, and {len(og)} Chapter 1 OGs in the shop.")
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
yt = f"This Week's Fortnite Item Shop 🛒 One-Punch Man, Solo Leveling, WWE & {len(og)} OGs (Nov 24 - Nov 30)"
assert len(yt) <= 100, len(yt)
json.dump({"youtubeTitle": yt,
           "youtube": "#EpicPartner Everything that hit the Fortnite Item Shop this week 🛒 One-Punch Man, Solo Leveling:ARISE, Persona 5 Royal, "
                      "Amazing Digital Circus, Addison Rae, KizunaAI, Puss in Boots, Daft Punk, Doki Doki Literature Club!, Scott Pilgrim, "
                      "five WWE bundles, MrSavage, TheGrefg and Clix, today's Black Clover Bundle, "
                      f"and {len(og)} Chapter 1 OGs, with every price.\n\nWhich bundle did you grab this week? Tell me in the comments 👇\n\nUse code BAD in the Item Shop 💛\n\n{{chapters}}\n\n#Fortnite #FortniteItemShop #OnePunchMan",
           "tags": ["fortnite", "fortnite item shop", "item shop this week", "one punch man fortnite", "solo leveling fortnite", "wwe fortnite", "black clover fortnite", "fortnite og skins"],
           "thumb": {"lines": ["THIS WEEK'S"], "big": "ITEM SHOP", "chip": "NOV 24 - NOV 30",
                     "chars": [featured("Saitama"), featured("Asta")]}}, open(D + "/post.json", "w"), indent=1, ensure_ascii=False)
print(len(P), "phrases,", len(S), "segments,", len(C), "claims,", sum(len(x["text"].split()) for x in P), "words")

"""What Changed on the map in v43.10: the places added and removed between the 2026-11-11 snapshot (v43.00 map) and
today's map.json, pinned on the unlabeled official map. Removed places are pinned at their old coordinates from the
saved snapshot. Facts: sources/map-changes.json (folded from brand/badroyale/sources/history/2026-11-11-map.json and
today's map.json), sources/map.json; directions as in new_where.py. Run from anywhere."""
import json, math, os, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SRC = os.path.join(BR, "sources")
sys.path.insert(0, os.path.join(BR, "auto"))
import new_where as W
now = json.load(open(os.path.join(SRC, "map.json")))["data"]["pois"]
old = json.load(open(os.path.join(SRC, "history", "2026-11-11-map.json")))["data"]["pois"]
named = [p for p in now if ".POI." in p["id"]]
a = [W.px(p) for p in named]
W.C[0], W.C[1] = sum(x for x, y in a) / len(a), sum(y for x, y in a) / len(a)
on, nn = {p["name"]: p for p in old}, {p["name"]: p for p in now}
added = [nn[k] for k in nn if k not in on]
gone = [on[k] for k in on if k not in nn]
assert len(added) == 2 and len(gone) == 3, ([p["name"] for p in added], [p["name"] for p in gone])
kind = lambda p: "named location" if ".POI." in p["id"] else "landmark"
where = lambda p: W.direction(*W.px(p)).replace(" of the island", "").replace("the island", "the map")
m = lambda p, q: math.hypot(p["location"]["x"] - q["location"]["x"], p["location"]["y"] - q["location"]["y"]) / 100

os.makedirs(os.path.join(HERE, "sources"), exist_ok=True)
shutil.copy(os.path.join(SRC, "map.json"), os.path.join(HERE, "sources", "map.json"))
man = json.load(open(os.path.join(SRC, "manifest.json")))
mf = next(f for f in man["files"] if f["file"] == "map.json")
json.dump({"note": "Map POIs in the snapshot saved by fetch_sources.py on 2026-11-11 (v43.00) and in today's map.json; names added and gone in between, with coordinates.",
           "added": [{"name": p["name"], "id": p["id"], "location": p["location"]} for p in added],
           "gone": [{"name": p["name"], "id": p["id"], "location": p["location"]} for p in gone],
           "count_2026_11_11": len(old), "count_today": len(now)},
          open(os.path.join(HERE, "sources", "map-changes.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"via": man.get("via", "fortnite-api.com"), "files": [mf, {"file": "map-changes.json", "source": "Map POIs: saved 2026-11-11 snapshot vs today's map.json",
           "url": mf["url"], "fetched_utc": mf["fetched_utc"], "note": "fetched_utc is today's map fetch; the Nov 11 POIs are the saved snapshot of that day"}]},
          open(os.path.join(HERE, "sources", "manifest.json"), "w"), indent=1)

GREEN, RED = "#3BE07A", "#FF4D4D"
W2 = {2: "Two", 3: "three"}
phr = [{"text": f"The Fortnite map isn't the same as on November 11th. {W2[len(added)]} places were added, and {W2[len(gone)]} were removed. Here's every change.", "pause": 0.25}]
shots = [{"p": 0, "x": W.C[0], "y": W.C[1], "z": 0.55}]
pins, claims = [], [{"text": f"{len(old)} places on Nov 11, {len(now)} today: {len(added)} added, {len(gone)} gone", "source": "map-changes.json",
                     "match": [p["name"] for p in added + gone] + [f'"count_today": {len(now)}']}]


def show(p, new, line):
    x, y = W.px(p)
    phr.append({"text": line, "pause": 0.3})
    i = len(phr) - 1
    shots.append({"p": i, "x": round(x, 1), "y": round(y, 1), "z": 1.25, "ease": "out5", "whoosh": 1})
    pins.append({"x": round(x, 1), "y": round(y, 1), "p": i, "dt": 0.1, "label": p["name"], "lx": -160, "ly": 90,
                 "color": GREEN if new else RED, "labUntil": i + 1})
    claims.append({"text": f"{p['name']}: {kind(p)}, {'added' if new else 'removed'}, {where(p)}", "source": "map-changes.json", "match": [p["name"]],
                   "visual": f"map pixel ({x:.0f}, {y:.0f}) from {'today' if new else 'the Nov 11 snapshot'}"})


bb, ll = nn["Buggy's Beachhead"], on["Loot Lagoon"]
d = int(round(m(bb, ll) / 10.0) * 10)
show(ll, False, f"Gone: Loot Lagoon, a named location {where(ll)}.")
show(bb, True, f"New: Buggy's Beachhead, a named location {where(bb)}, about {d} meters from where Loot Lagoon was.")
claims.append({"text": f"Buggy's Beachhead ~{d} m from Loot Lagoon's old spot", "source": "map-changes.json", "match": ["Buggy's Beachhead", "Loot Lagoon"],
               "visual": "distance between the two POI coordinates"})
for p in gone:
    if p["name"] != "Loot Lagoon":
        show(p, False, f"Gone: {p['name']}, a {kind(p)} {where(p)}.")
for p in added:
    if p["name"] != "Buggy's Beachhead":
        show(p, True, f"New: {p['name']}, a {kind(p)} {where(p)}.")
phr.append({"text": f"That leaves {len(now)} places on the map. Which one do you miss? Tell me in the comments!", "pause": 0.25})
shots.append({"p": len(phr) - 1, "x": W.C[0], "y": W.C[1], "z": 0.55, "ease": "out5", "whoosh": 1})
phr += [{"text": "Use code BAD in the Item Shop. It really helps the channel.", "pause": 0.25},
        {"text": "Thank you for watching! Follow for more daily content.", "pause": 0.3}]
shots.append({"p": "end", "x": W.C[0], "y": W.C[1], "z": 0.6})
scene = {"title": ["What changed", "on the Fortnite map"], "map": "blank", "titleSize": 56, "shots": shots, "pins": pins,
         "caption": f"#EpicPartner What changed on the Fortnite map 🗺️ {len(added)} new places, {len(gone)} gone\nUse code BAD in the Item Shop 💛\n#fortnite #fortnitemap",
         "claims": claims}
open(os.path.join(HERE, "scene.js"), "w").write("/* BAD ROYALE · What changed on the map (v43.10). Facts: sources/. */\nwindow.SCENE = TPL.map("
                                               + json.dumps(scene, indent=1, ensure_ascii=False) + ");\n")
json.dump({"phrases": phr}, open(os.path.join(HERE, "vo.json"), "w"), indent=1, ensure_ascii=False)
cap = (f"#EpicPartner What changed on the Fortnite map since Nov 11 🗺️ New: " + " and ".join(p["name"] for p in added) + ". "
       f"Gone: " + ", ".join(p["name"] for p in gone[:-1]) + f" and {gone[-1]['name']}\nWhich one do you miss? 👇\nUse code BAD in the Item Shop 💛")
json.dump({"tiktok": cap + "\n#fortnite #fortnitemap #fortnitelocations", "tiktokTitle": "What changed on the Fortnite map 🗺️",
           "instagram": cap + "\n#fortnite #fortnitemap #fortnitelocations", "facebook": cap, "facebookTitle": "What changed on the Fortnite map",
           "youtube": cap + "\n#Fortnite #FortniteMap #Shorts", "youtubeTitle": f"What Changed on the Fortnite Map: {len(added)} New Places, {len(gone)} Gone 🗺️ #Shorts",
           "tags": ["fortnite", "fortnite map", "fortnite map changes", "fortnite new places", "fortnite locations"],
           "cover": {"lines": ["MAP"], "big": "CHANGES", "chip": f"{len(added)} NEW · {len(gone)} GONE", "map": [round(W.C[0], 1), round(W.C[1], 1)]}},
          open(os.path.join(HERE, "post.json"), "w"), indent=1, ensure_ascii=False)
print([p["text"] for p in phr])

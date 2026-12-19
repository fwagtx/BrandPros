"""CÓDIGO BAD · daily data builder.
    python3 make_day.py YYYY-MM-DD
Fetches the Item Shop in pt-BR from fortnite-api.com, saves shop/<day>/src/shop-ptbr.json, downloads the art it needs,
writes shop/<day>/plan-ptbr.json and the three shorts' data files (video/dia-<day>/s1..s3.js) plus the long video's
items.js and vo.json (video/long-<day>-og25/). Run from brand/codigobad/.
"""
import json, re, os, sys, urllib.request
day = sys.argv[1]
S = f"shop/{day}"; os.makedirs(S + "/src", exist_ok=True); os.makedirs(S + "/img", exist_ok=True)
for name, url in (("shop-ptbr", "https://fortnite-api.com/v2/shop?language=pt-BR"), ("news-ptbr", "https://fortnite-api.com/v2/news?language=pt-BR")):
    urllib.request.urlretrieve(url, f"{S}/src/{name}.json")
s = json.load(open(f"{S}/src/shop-ptbr.json"))["data"]
assert s["date"][:10] == day, f"live shop is {s['date'][:10]}, not {day}: wait for the reset"
def intro(it):
    t = (it.get("introduction") or {}).get("text", "") or ""; m = re.search(r"(\d+).*?(\d+)", t); return (int(m.group(1)), int(m.group(2))) if m else None
def img(it): im = it.get("images") or {}; return im.get("featured") or im.get("icon")
SMALL = {"e", "de", "da", "do", "das", "dos", "o", "a", "os", "as", "em", "no", "na", "com", "por"}
ACRO = {"BMW", "AMG", "GT", "GTD", "GTR", "EVO", "TMNT", "NFL", "NBA", "DC", "WWE", "RS", "SUV", "II", "III", "IV"}
def fixcase(n, ref=None):
    if not n or n != n.upper() or not any(c.isalpha() for c in n): return n
    known = {x.lower(): x for x in re.findall(r"[\w$'.-]+", ref or "")}  # keep the shop tab's own casing (SypherPK)
    known.update({x.lower(): x for x in ACRO})  # 12 Dec: car models and acronyms keep their capitals (BMW M4 GT3 EVO)
    w = n.lower().split(" ")
    return " ".join(known.get(x) or (x.upper() if re.search(r"\d", x) and re.search(r"[a-z]", x) and len(x) <= 4 else None) or (x if (i and x in SMALL) else x[:1].upper() + x[1:]) for i, x in enumerate(w))
bid = lambda name: "bundle_" + re.sub(r"\W", "_", name)
rows = []
for e in s["entries"]:
    items = e.get("brItems") or []; b = e.get("bundle")
    if not items and not b: continue
    m = items[0] if items else None
    rows.append(dict(id=(bid(b["name"]) if b and b.get("image") else (m["id"] if m else e.get("offerId"))), name=fixcase(b["name"] if b else m["name"], (e.get("layout") or {}).get("name")), bundle=bool(b) or len(items) >= 3, n=len(items),
        type=(m["type"]["value"] if m else "bundle"), typeLabel=(("Traje" if m["type"]["value"] == "outfit" else m["type"]["displayValue"]) if m else "Pacote"), rarity=("bundle" if (b or len(items) >= 3) else m["rarity"]["value"]), rarityLabel=(m["rarity"]["displayValue"] if m else ""),
        final=e["finalPrice"], regular=e["regularPrice"], inDate=e.get("inDate", "")[:10], outDate=e.get("outDate", "")[:10], intro=intro(m) if m else None,
        img=(b["image"] if b and b.get("image") else (img(m) if m else None)), setName=(None if not m or re.fullmatch(r"Set_\d+", (m.get("set") or {}).get("value") or "Set_0") else m["set"]["value"]), members=[x["id"] for x in items]))
new = [r for r in rows if r["inDate"] == day]; leaving = [r for r in rows if r["outDate"] == day]
bundles = sorted([r for r in rows if r["bundle"]], key=lambda r: -(r["regular"] - r["final"]))
outfits = [r for r in rows if r["type"] == "outfit" and not r["bundle"]]
# 14 Dec: country editions of one skin (Mestra Magnata (CAN), (FRA), ...) count once, under the plain name, so they cannot fill a top-5 or top-25 list
_grp = {}
for r in outfits: _grp.setdefault(re.sub(r" \([A-Z]{3}\)$", "", r["name"]), []).append(r)
outfits = []
for base, rs in _grp.items():
    r = dict(next((x for x in rs if x["name"] == base), rs[0])); r["name"] = base
    if len(rs) > 1: r["setName"] = f"{len(rs)} versões de país"
    outfits.append(r)
oldest = sorted([r for r in outfits if r["intro"]], key=lambda r: r["intro"])
json.dump(dict(date=day, new=new, leaving=leaving, bundles=bundles, oldest=oldest[:30], rows=rows), open(f"{S}/plan-ptbr.json", "w"), ensure_ascii=False, indent=1)
num = lambda n: f"{n:,}".replace(",", ".")
def fetch(r):
    p = f"{S}/img/{r['id']}.png"
    if r["img"] and not os.path.exists(p): urllib.request.urlretrieve(r["img"], p)
def item(n, r, facts, frm): fetch(r); return dict(n=n, name=r["name"], id=r["id"], r=r["rarity"], price=r["final"], frm=frm, facts=facts, label=f"#{n} · {num(r['final'])} v-bucks")
def dpt(d): m = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]; return f"{int(d[8:10])} de {m[int(d[5:7]) - 1]}"
D = f"video/dia-{day}"; os.makedirs(D, exist_ok=True)
def write(key, hook, sub, teaser, worth, picks, recapQ):
    items = [item(5 - i, r, f, max(100, int(r["final"] * 0.22))) for i, (r, f) in enumerate(picks)]
    open(f"{D}/{key}.js", "w").write("window.GRABS=" + json.dumps(dict(hook=hook, sub=sub, wait="espera o #1 👀", teaser=teaser, worth=worth, items=items, recapQ=recapQ, imgBase=f"../shop/{day}/img/"), ensure_ascii=False) + ";\n")
# S1 rotates by weekday: Mon/Fri bundles with the biggest saving, Wed/Sun OG check, Tue/Thu/Sat priciest outfits
import datetime
wd = datetime.date.fromisoformat(day).weekday()
import glob
used = set()
for f in glob.glob("video/dia-*/s1-pacotoes.js") + glob.glob("video/dia-*/s2-chegou-hoje.js"):
    d0 = f.split("dia-")[1][:10]
    if d0 < day and (datetime.date.fromisoformat(day) - datetime.date.fromisoformat(d0)).days <= 7:
        try: used |= {i["name"] for i in json.loads(open(f).read().split("=", 1)[1].rstrip(";\n"))["items"]}
        except Exception: pass
top_new = {r["name"] for r in sorted(new, key=lambda r: -r["final"])[:5]}
# 11 Dec: an outfit already shown inside one of the 12:30 short's bundles (Sonho in Pacotão dos Sonhos) must not repeat at 14:30
in_top = {i for r in sorted(new, key=lambda r: -r["final"])[:5] if r["bundle"] for i in r["members"]}
back = sorted([r for r in new if r["type"] == "outfit" and r["intro"] and not r["bundle"] and r["outDate"] != day and r["name"] not in top_new and r["id"] not in in_top], key=lambda r: r["intro"])
strict = [r for r in back if not any((r.get("setName") or "\x00").lower() in t.lower() for t in top_new)]
back = strict if len(strict) >= 5 else back
# if an older returning outfit was skipped (it is already in the 12:30 short), "the 5 most OG" would be false
older_skipped = back[:5] and any(r["type"] == "outfit" and r["intro"] and not r["bundle"] and r["intro"] < back[:5][-1]["intro"] and r not in back for r in new)
BACK_HOOK = ["voltou pra loja hoje 🔁", "mais 5 trajes OG que voltaram"] if older_skipped else ["voltou pra loja hoje 🔁", "os 5 trajes mais OG que chegaram"]
# outfits leaving tonight belong to the 16:30 short; keep them out of the 14:30 one when 5 others exist
c5src = [r for r in outfits if r["outDate"] != day]; c5src = c5src if len(c5src) >= 5 else outfits
c5 = list(reversed(sorted(c5src, key=lambda r: (-r["final"], r["name"]))[:5]))
stale = sum(1 for r in (oldest[:5] if wd in (2, 6) else c5) if r["name"] in used or r["outDate"] == day)
# Test week of 30 Nov 2026 (one variable): returning-outfits angle is the default 14:30 short every day
fresh_back = [r for r in back if r["name"] not in used]
back = fresh_back if len(fresh_back) >= 5 else back
older_skipped = back[:5] and any(r["type"] == "outfit" and r["intro"] and not r["bundle"] and r["intro"] < back[:5][-1]["intro"] and r not in back for r in new)
BACK_HOOK = ["voltou pra loja hoje 🔁", "mais 5 trajes OG que voltaram"] if older_skipped else ["voltou pra loja hoje 🔁", "os 5 trajes mais OG que chegaram"]
if back[:5] and back[0]["intro"][0] >= 3:  # nothing from chapters 1-2: do not call them OG
    BACK_HOOK = ["voltou pra loja hoje 🔁", "5 trajes que voltaram hoje"]
BACK_TEASER = "o mais antigo que voltou hoje 👀" if back[:5] and back[0]["intro"][0] >= 3 else "o mais OG que voltou hoje 👀"
# Test week 30 Nov-6 Dec ended 7 Dec: returning angle lagged the channel lift (+11% vs +34-42%), back to weekday rotation
S1_DONE = False
if S1_DONE:
    k5 = list(reversed(back[:5]))
    write("s1-pacotoes", BACK_HOOK, f"pelo capítulo e temporada de lançamento · {dpt(day)}", BACK_TEASER, "vale",
          [(r, [f"traje · capítulo {r['intro'][0]}, temporada {r['intro'][1]}", f"{r['rarityLabel'].lower()}" + (f" · {r['setName'].lower()}" if r.get("setName") else ""), "voltou hoje 🔁"]) for r in k5], "qual você estava esperando? 👇")
elif wd in (2, 6):
    o5 = list(reversed(oldest[:5]))
    write("s1-pacotoes", ["OG check 👴", "os 5 trajes mais antigos de hoje"], f"pelo capítulo e temporada de lançamento · {dpt(day)}", "o mais OG da loja de hoje 👀", "vale",
          [(r, [f"traje · capítulo {r['intro'][0]}, temporada {r['intro'][1]}", f"{r['rarityLabel'].lower()}" + (f" · {r['setName'].lower()}" if r.get("setName") else ""), "você tem esse? 👀"]) for r in o5], "qual desses você tem no armário? 👇")
elif wd in (1, 3, 5):
    write("s1-pacotoes", ["loja do Fortnite de hoje 🛒", "os 5 trajes mais caros"], f"os trajes mais caros da loja de itens, {dpt(day)}", "o traje mais caro de hoje 👀", "vale",
          [(r, [f"traje · {r['rarityLabel'].lower()}"] + ([f"capítulo {r['intro'][0]}, temporada {r['intro'][1]}"] if r["intro"] else []) + ([f"sai da loja em {dpt(r['outDate'])} ⏰"] if r["outDate"] else []) + ["vale pegar? ☠"]) for r in c5], "qual você pega? 👇")
pool = [r for r in bundles if r["outDate"] != day and r["inDate"] != day and r["name"] not in used] or [r for r in bundles if r["outDate"] != day and r["inDate"] != day] or bundles
pool = [r for r in pool if r["n"] > 0 and r["regular"] - r["final"] >= 1000]
b5 = list(reversed(pool[:5]))
back = sorted([r for r in new if r["type"] == "outfit" and r["intro"] and not r["bundle"] and r["id"] not in in_top and r["name"] not in top_new], key=lambda r: r["intro"])
if S1_DONE: pass
elif wd in (0, 4) and len(pool) < 5 and len(back) >= 5:
    # not enough fresh bundle deals: the returning OG outfits among today's arrivals
    v5 = list(reversed(back[:5]))
    skipped_older = any(r["type"] == "outfit" and r["intro"] and not r["bundle"] and r not in back and r["intro"] < back[4]["intro"] for r in new)
    write("s1-pacotoes", ["voltou pra loja hoje 🔁", "mais 5 trajes OG que voltaram" if skipped_older else "os 5 trajes mais OG que chegaram"], f"entre os {len(new)} itens novos de hoje · {dpt(day)}", "o mais OG que voltou hoje 👀", "vale",
          [(r, [f"traje · capítulo {r['intro'][0]}, temporada {r['intro'][1]}", "voltou pra loja hoje 🔁"] + ([f"sai em {dpt(r['outDate'])} ⏰"] if r["outDate"] else []) + ["você estava esperando? 👀"]) for r in v5], "qual você estava esperando? 👇")
elif wd in (0, 4) and len(pool) < 5:
    c5 = list(reversed(sorted(outfits, key=lambda r: (-r["final"], r["name"]))[:5]))
    write("s1-pacotoes", ["loja do Fortnite de hoje 🛒", "os 5 trajes mais caros"], f"os trajes mais caros da loja de itens, {dpt(day)}", "o traje mais caro de hoje 👀", "vale",
          [(r, [f"traje · {r['rarityLabel'].lower()}"] + ([f"capítulo {r['intro'][0]}, temporada {r['intro'][1]}"] if r["intro"] else []) + ["vale pegar? ☠"]) for r in c5], "qual você pega? 👇")
elif wd in (0, 4): write("s1-pacotoes", ["loja do Fortnite de hoje 🛒", "5 pacotões com a maior economia"], f"quanto você economiza em cada pacotão, {dpt(day)}", "a maior economia de hoje 👀", "por",
      [(r, [f"pacote · {r['n']} itens", f"em vez de {num(r['regular'])} v-bucks", f"economia de {num(r['regular'] - r['final'])} 💚"] + ([f"sai da loja em {dpt(r['outDate'])} ⏰"] if r["outDate"] else [])) for r in b5], "qual pacotão você pega? 👇")
# S2: priciest new items
n5 = list(reversed(sorted(new, key=lambda r: -r["final"])[:5]))
write("s2-chegou-hoje", ["chegou hoje na loja 🆕", "os 5 itens novos mais caros"], f"{len(new)} itens novos na loja de itens, {dpt(day)}", "o mais caro que chegou hoje 👀", "vale",
      [(r, ([f"pacote · {r['n']} itens · novo hoje 🆕" if r["n"] else "pacote · novo hoje 🆕"] if r["bundle"] else [f"{r['typeLabel'].lower()} · novo hoje 🆕"]) + ([f"em vez de {num(r['regular'])} v-bucks"] if r["regular"] > r["final"] else []) + ([f"capítulo {r['intro'][0]}, temporada {r['intro'][1]}"] if (r["intro"] and not r["bundle"]) else []) + ["você pegaria? 👀"]) for r in n5], "qual você pega primeiro? 👇")
# S3: priciest leaving tonight
l5 = list(reversed(sorted(leaving, key=lambda r: -r["final"])[:5]))
write("s3-sai-hoje", ["sai da loja hoje à noite ⏰", "os 5 mais caros que vão embora"], f"{len(leaving)} itens saem às 21h, horário de Brasília · {dpt(day)}", "o mais caro que sai hoje 👀", "vale",
      [(r, [((f"pacote · {r['n']} itens" if r["n"] else "pacote") if r["bundle"] else r["typeLabel"].lower() + (f" · capítulo {r['intro'][0]}, temporada {r['intro'][1]}" if r["intro"] else "")), "sai da loja hoje às 21h", "última chance ⏰"]) for r in l5], "vai pegar algum antes de sair? 👇")
# long: topic rotation (test week from 14 Dec 2026, the week's one variable): Mon 25 priciest outfits, Wed 25 oldest (control), Sat 25 newest releases
TOPIC = {0: "caros25", 2: "og25", 5: "novos25"}.get(wd, "og25")
withintro = [r for r in outfits if r["intro"]]
if TOPIC == "caros25": L = sorted(withintro, key=lambda r: (-r["final"], r["intro"]))[:25]
elif TOPIC == "novos25": L = sorted(withintro, key=lambda r: (tuple(-x for x in r["intro"]), -r["final"]))[:25]
else: L = oldest[:25]
[fetch(r) for r in L]
U = ["", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze", "catorze", "quinze", "dezesseis", "dezessete", "dezoito", "dezenove", "vinte", "vinte e um", "vinte e dois", "vinte e três", "vinte e quatro", "vinte e cinco", "vinte e seis", "vinte e sete", "vinte e oito", "vinte e nove", "trinta"]
def say_vb(v):  # V-Bucks prices are multiples of 100 up to 9.900
    th, h = divmod(v, 1000); H = ["", "cem", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]
    a = ("mil" if th == 1 else f"{U[th]} mil") if th else ""
    b = H[h // 100] if h % 100 == 0 else str(h)
    return (a + (" e " if a and b else "") + b) or "zero"
months = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
dlong = f"{int(day[8:10])} de {months[int(day[5:7]) - 1]}"; dsay = f"{U[int(day[8:10])]} de {months[int(day[5:7]) - 1]}"
COPY = {
  "og25": dict(what="mais antigos", order=("Do mais novo pro mais OG. Vamos lá!", None), title="os 25 trajes mais OG", sub="do mais novo pro mais antigo 👀", end="qual desses você tem no armário? 👇", ask="Qual desses você tem no armário?", t1="25 trajes", t2="mais OG", badge=lambda r: f"#1 é do Capítulo {r['intro'][0]} ☠"),
  "caros25": dict(what="mais caros", order=("Do mais barato pro mais caro. Vamos lá!", None), title="os 25 trajes mais caros", sub="do mais barato pro mais caro 💰", end="qual desses você pegaria? 👇", ask="Qual desses você pegaria?", t1="25 trajes", t2="mais caros", badge=lambda r: f"#1 custa {num(r['final'])} v-bucks 💰"),
  "novos25": dict(what="mais novos", order=("Do mais antigo pro lançamento mais recente. Vamos lá!", None), title="os 25 trajes mais novos", sub="do mais antigo pro mais recente 🆕", end="qual desses você pegaria? 👇", ask="Qual desses você pegaria?", t1="25 trajes", t2="mais novos", badge=lambda r: f"#1 é do Capítulo {r['intro'][0]}, Temporada {r['intro'][1]} 🆕"),
}[TOPIC]
lines = [{"text": f"Esses são os 25 trajes {COPY['what']} da loja do Fortnite de hoje, {dlong}.", "say": f"Esses são os vinte e cinco trajes {COPY['what']} da loja do Fortnite de hoje, {dsay}.", "pause": 0.3}, {"text": COPY["order"][0], "pause": 0.5}]
items = []
for k, r in enumerate(reversed(L)):
    n = len(L) - k; c, t = r["intro"]
    lines.append({"text": f"Número {n}: {r['name']}.", "say": f"Número {U[n]}: {r['name']}.", "pause": 0.25})
    if TOPIC == "caros25":
        lines.append({"text": f"{num(r['final'])} V-Bucks. Lançado no Capítulo {c}, Temporada {t}.", "say": f"{say_vb(r['final'])} vi-baks. Lançado no Capítulo {U[c]}, Temporada {U[t]}.", "pause": 0.6})
    else:
        lines.append({"text": f"Lançado no Capítulo {c}, Temporada {t}. {num(r['final'])} V-Bucks.", "say": f"Lançado no Capítulo {U[c]}, Temporada {U[t]}. {say_vb(r['final'])} vi-baks.", "pause": 0.6})
    items.append(dict(n=n, name=r["name"], id=r["id"], r=r["rarity"], rarityLabel=r["rarityLabel"], price=r["final"], chapter=c, season=t, setName=r.get("setName")))
lines += [{"text": COPY["ask"], "pause": 0.3}, {"text": "Usa o código BAD na Loja de Itens. Isso ajuda muito o canal.", "say": "Usa o código béd na Loja de Itens. Isso ajuda muito o canal.", "pause": 0.3}, {"text": "Valeu por assistir! Segue pra mais conteúdo todo dia.", "pause": 0.4}]
LD = f"video/long-{day}-{TOPIC}"; os.makedirs(LD, exist_ok=True)
json.dump({"voice": "pf_dora", "speed": 1.15, "lang": "pt-br", "lead": 0.3, "mode": "flow", "mic": False, "phrases": lines}, open(f"{LD}/vo.json", "w"), ensure_ascii=False, indent=1)
copy = dict(title=COPY["title"], sub=COPY["sub"], end=COPY["end"], t1=COPY["t1"], t2=COPY["t2"], badge=COPY["badge"](L[0]), endLabel="price" if TOPIC == "caros25" else "season")
open(f"{LD}/items.js", "w").write("window.LONG=" + json.dumps(dict(items=items, imgBase=f"../shop/{day}/img/", date=dlong, topic=TOPIC, copy=copy), ensure_ascii=False) + ";\n")
print("ok", day, "new", len(new), "leaving", len(leaving), "bundles", len(bundles), "long", TOPIC, [(r["name"], r["intro"], r["final"]) for r in L[:3]])

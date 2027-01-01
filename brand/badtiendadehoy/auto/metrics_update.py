"""Write Metricool rows into auto/metrics.json (DAY run step 2). Never invents a number: missing stays None.

    python3 metrics_update.py <data.json> <as_of>

data.json holds the rows exactly as getAnalyticsDataByMetrics returned them:
  ig  [url, published yyyymmddhhmmss, IGRE23 views, IGRE30 skip rate, IGRE24 avg watch, IGRE09 interactions, IGRE11 reach]
  yt  [url, published, YTVP views, avg view duration, likes, comments]
  fb  [url, published, FBRE views, avg time watched]
  tk  [url, TKPO07 views, TKPO08 likes]            (published time comes from the video id)
  th  [url, text, THPO08 views, THPO10 replies, THPO09 likes]
  fol [TKEV07, IGEV01, YTEV01, FBEV17, THEV01, yyyymmdd]
Rows are matched by URL; a new URL gets kind/day from the ledger post scheduled within 30 min of its publish time
(else the UTC hour: < 6 -> shop of that UTC date, < 20 -> spot, else long) or, for Threads, from its text and the ledger.
"""
import datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
       "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}


def num(x):
    if x is None or x == "":
        return None
    f = float(x)
    return int(f) if f.is_integer() else f


def norm(u):
    # YouTube's video id lives in the query (watch?v=ID): keep it, or every YouTube row collapses into one.
    m = re.search(r"youtube\.com/(?:watch\?(?:.*&)?v=|shorts/)([\w-]{11})", u)
    if m:
        return "https://www.youtube.com/watch?v=" + m.group(1)
    return u.split("?")[0].rstrip("/")


def kind_day(ts, ledger=()):
    """The ledger post scheduled within 30 min of the publish time decides (a make-up shop at 1 PM is still a shop);
    otherwise fall back to the UTC hour (< 6 shop, < 20 spot, else long)."""
    t = datetime.datetime.strptime(ts, "%Y%m%d%H%M%S").replace(tzinfo=datetime.UTC)
    near = [(abs((datetime.datetime.fromisoformat(r["at"]) - t).total_seconds()), r) for r in ledger
            if r.get("kind") in ("shop", "spot", "long") and r.get("at")]
    # a network re-posted on its own later (e.g. the 2026-12-24 shop's YouTube after a quota error) belongs to that entry
    near += [(abs((datetime.datetime.fromisoformat(r["youtube_retry"]["at"]) - t).total_seconds()), r) for r in ledger
             if r.get("kind") in ("shop", "spot", "long") and (r.get("youtube_retry") or {}).get("at")]
    near = [x for x in near if x[0] <= 1800]
    if near:
        r = min(near, key=lambda x: x[0])[1]
        return r["kind"], r.get("D") or r.get("day") or r.get("P") or r["at"][:10]
    d = f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}"
    h = int(ts[8:10])
    return ("shop" if h < 6 else "spot" if h < 20 else "long"), d


def main(data_path, as_of):
    D = json.load(open(data_path))
    mp = os.path.join(HERE, "metrics.json")
    M = json.load(open(mp))
    L = json.load(open(os.path.join(HERE, "ledger.json")))
    idx = {norm(r["url"]): r for r in M if r.get("url")}
    new, upd, miss = [], 0, []

    def put(url, net, vals, kind=None, day=None, ts=None):
        nonlocal upd
        r = idx.get(norm(url))
        if r:
            r.update(vals); r["as_of"] = as_of; upd += 1
            return
        if not kind:
            kind, day = kind_day(ts, L)
        r = dict(key=f"{kind}:{day}|{net}", kind=kind, day=day, network=net, url=norm(url), as_of=as_of, **vals)
        M.append(r); idx[norm(url)] = r; new.append(r["key"])

    for u, ts, v, sk, aw, it, rc in D.get("ig", []):
        put(u, "instagram", dict(views=num(v), skip_rate=num(sk), avg_watch_time=num(aw), interactions=num(it), reach=num(rc)), ts=ts)
    for u, ts, v, avd, lk, _c in D.get("yt", []):
        put(u, "youtube", dict(views=num(v), avg_view_duration=num(avd), likes=num(lk)), ts=ts)
    for u, ts, v, at in D.get("fb", []):
        put(u, "facebook", dict(views=num(v), avg_time_watched=num(at)), ts=ts)
    for u, v, lk in D.get("tk", []):
        vid = re.search(r"/video/(\d+)", u).group(1)
        ts = datetime.datetime.fromtimestamp(int(vid) >> 32, datetime.UTC).strftime("%Y%m%d%H%M%S")
        put(f"https://www.tiktok.com/@codigo.bad/video/{vid}", "tiktok", dict(views=num(v), likes=num(lk)), ts=ts)
    for u, t, v, rp, lk in D.get("th", []):
        vals = dict(views=num(v), replies=num(rp), likes=num(lk))
        if norm(u) in idx:
            put(u, "threads", vals); continue
        m = re.search(r"La tienda de Fortnite de hoy, (\d+) de (\w+)", t)
        if m:
            # Year from as_of, or the year before when that date would be more than 2 days ahead
            # (2027-01-01: the year was fixed at 2026, so the Jan 1 shop row went to 2026-01-01).
            y = int(as_of[:4]); md = (MES[m.group(2)], int(m.group(1)))
            if datetime.date(y, *md) > datetime.date.fromisoformat(as_of) + datetime.timedelta(days=2):
                y -= 1
            put(u, "threads", vals, "shop", f"{y}-{md[0]:02d}-{md[1]:02d}"); continue
        m = re.search(r"Lote del día: ([^🛒\n]+)", t)
        if m:
            rec = [r for r in L if r.get("kind") == "spot" and r.get("match", "").strip().endswith(m.group(1).strip())]
            if rec:
                put(u, "threads", vals, "spot", rec[-1].get("day") or rec[-1]["at"][:10]); continue
        first = t.split("\n")[0]
        # Only posts already due by as_of, and a full-prefix match beats the 12-character one
        # (2026-12-12: Dec 11 and Dec 18 both start "Viernes de tienda 🛒"; the Dec 11 row went to Dec 18).
        rec = [r for r in L if r.get("kind") == "threads" and r.get("match") and r["at"][:10] <= as_of
               and (t.startswith(r["match"]) or first.startswith(r["match"][:12]))]
        rec.sort(key=lambda r: (t.startswith(r["match"]), r["at"]))
        if rec:
            put(u, "threads", vals, "threads", rec[-1]["at"][:10]); continue
        miss.append(first)
    for tk, ig, yt, fb, th, ymd in D.get("fol", []):
        day = f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:8]}"
        vals = dict(tiktok=num(tk), instagram=num(ig), youtube=num(yt), facebook=num(fb), threads=num(th),
                    note="raw evolution values as Metricool returned them (TKEV07, IGEV01, YTEV01, FBEV17, THEV01)")
        r = next((x for x in M if x.get("key") == f"followers:{day}"), None)
        if r:
            r.update(vals); r["as_of"] = as_of
        else:
            M.append(dict(key=f"followers:{day}", kind="followers", day=day, network="all", url=None, as_of=as_of, **vals))
            new.append(f"followers:{day}")
    json.dump(M, open(mp, "w"), ensure_ascii=False, indent=1)
    print("updated", upd, "new", new, "unmatched", miss, "total", len(M))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

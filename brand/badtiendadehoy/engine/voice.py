"""Voice track for a Bad Tienda de Hoy shop video: the locked voz-3 host (Qwen3-TTS, cloned from voice/voz-3-mujer-hype.wav).

    python3 voice.py <model_dir> <shop_dir> [--hook greet|stat] [--lines lines.json]

Writes <shop_dir>/vo/voice.wav (the whole video's length, every line placed at its segment) and <shop_dir>/vo/lines.json.
Lines are written from episode.json unless --lines gives them (one per segment: intro, bundle, 8 items, grid, code).
Each line must fit its segment so the cuts and the music stay in sync: a take that is too long is retried (3 takes),
then sped up by at most 12%; anything still too long is reported as TOO_LONG and the build fails its check.
"""
import argparse, json, os, random, re, subprocess, sys, time
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from timeline import STARTS, END  # noqa: E402

LEAD = 0.12          # the voice starts this long after the cut
TAIL = 0.15          # and stops this long before the next one
MAX_SPEEDUP = 1.12

# ------------------------------------------------------------------ Spanish numbers and names, said the right way
UNI = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis "
       "diecisiete dieciocho diecinueve veinte").split()
DEC = {30: "treinta", 40: "cuarenta", 50: "cincuenta", 60: "sesenta", 70: "setenta", 80: "ochenta", 90: "noventa"}
CEN = {200: "doscientos", 300: "trescientos", 400: "cuatrocientos", 500: "quinientos", 600: "seiscientos",
       700: "setecientos", 800: "ochocientos", 900: "novecientos"}


def words(n):
    n = int(n)
    if n <= 20: return UNI[n]
    if n < 30: return "veinti" + {2: "dós", 3: "trés", 6: "séis"}.get(n - 20, UNI[n - 20])
    if n < 100: return DEC[n // 10 * 10] + ("" if n % 10 == 0 else " y " + UNI[n % 10])
    if n < 1000:
        if n == 100: return "cien"
        c = n // 100 * 100
        return ("ciento" if c == 100 else CEN[c]) + ("" if n % 100 == 0 else " " + words(n % 100))
    m = n // 1000
    return ("mil" if m == 1 else words(m) + " mil") + ("" if n % 1000 == 0 else " " + words(n % 1000))


def words_f(n):
    """Amounts of monedas V (feminine): doscientas, quinientas, veintiuna."""
    w = words(n).replace("ientos", "ientas")
    return w[:-3] + "una" if w.endswith("uno") else w


SAY = [("A$AP", "Asap"), ("PWR", "Power"), ("RX1", "R X uno"), ("Ironmouse", "Iron Mouse"), ("KizunaAI", "Kizuna AI"), ("PAC-MAN", "Pacman"), ("Pac-man", "Pacman"), ("Pac-Man", "Pacman"),
       # English creator names said the Spanish way (2026-12-20 Tfue short said "el lote de fue"; "Tifiú" came out right)
       ("Seafue", "Sifiú"), ("Tfue", "Tifiú"),
       # "Kim K" is said "Kim Kei" (2027-01-02 short said "Kim Ka festiva"); "Kim Kardashian" has no space after the K
       ("Kim K ", "Kim Kei "),
       # "Catwoman" came out "que tuman" (2026-12-30 shop); said the Mexican way, "Cat Gúman"
       ("Catwoman", "Cat Gúman"),
       # "Hotel Hazbin" came out "hotel Aspin" (silent h, 2027-01-02 shop); fans say "Jásbin"
       ("Hazbin", "Jásbin"), ("-", " ")]
LEET = str.maketrans("0134578", "OIEASTB")


def say(text):
    """Names as they are said: known spellings, and leetspeak names (T1BUR0N -> Tiburon) read as words.
    Tags in parentheses, like "Joker (P5R)", are left out: they're on screen and sound like noise."""
    text = re.sub(r"\s*\([^)]*\)", "", text).strip()
    for a, b in SAY:
        text = text.replace(a, b)
    words_ = []
    for w in text.split(" "):
        if sum(c.isdigit() for c in w) >= 2 and any(c.isalpha() for c in w):
            w = w.translate(LEET).capitalize()
        words_.append(w)
    return " ".join(words_)


import unicodedata as _ud
_plain = lambda s: "".join(c for c in _ud.normalize("NFD", s.lower()) if _ud.category(c) != "Mn")
_NUMWORDS = None


def numbers_in(text):
    """Every number in a line, whether written in words (as the script writes them) or digits (as Whisper hears them):
    'trece objetos… once mil novecientas' -> [13, 11900]; 'Trae 13 objetos, 11,900' -> [13, 11900]."""
    global _NUMWORDS
    if _NUMWORDS is None:
        _NUMWORDS = {}
        for n in range(1, 20001):
            for w in (words(n), words_f(n)):
                _NUMWORDS[tuple(_plain(w).split())] = n
                if w.endswith("uno"):
                    _NUMWORDS[tuple(_plain(w[:-1]).split())] = n          # veintiún, treinta y un
    out = []
    for chunk in re.split(r"(?<!\d)[.,]|[.,](?!\d)|[…!?¡¿:;()]", _plain(text)):     # punctuation ends a number
        out += _numbers_chunk(re.findall(r"\d[\d.,]*\d|\d|[a-zñ]+", chunk))
    return out


def _numbers_chunk(toks):
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t[0].isdigit():
            out.append(int(re.sub(r"[.,]", "", t))); i += 1; continue
        for k in range(min(8, len(toks) - i), 0, -1):
            ph = toks[i:i + k]
            n = _NUMWORDS.get(tuple(ph))
            if n is None:
                continue
            if ph[-1] in ("una", "uno", "un") and (k == 1 and not (i and toks[i - 1] == "numero") or k > 1 and ph[-2] != "y"):
                continue   # "una locura", "… doscientas. ¡Una…": an article, not a number
            out.append(n); i += k; break
        else:
            i += 1
    return out


def item_count(text):
    """The N of 'N objetos' in a line (words or digits), or None."""
    m = re.search(r"((?:\d+)|(?:[a-zñ]+(?: y [a-zñ]+)?))\s+objetos", _plain(text))
    if not m:
        return None
    ns = numbers_in(m.group(1))
    return ns[-1] if ns else None


def bundle_name(raw):
    """Official bundle name without its 'Lote (de)' prefix, any case; ALL-CAPS names in sentence case
    ('LOTE PUNTO EXTRA' -> 'Punto extra')."""
    n = raw.strip()
    for pre in ("lotes de ", "lote de ", "lotes ", "lote "):   # Epic also names some "Lotes X" ("Lotes Messi")
        if n.lower().startswith(pre):
            n = n[len(pre):].strip()
            break
    # the es-419 shop sometimes leaves the English name ("Kung Fu Panda Bundle", 2026-12-13): we already say "lote de"
    if n.lower().endswith(" bundle"):
        n = n[:-len(" bundle")].strip()
    if n.isupper() and len(n) > 4:
        n = n.capitalize()
    # names too long for a card or a voice slot get the short form people use (engine/short_names.json, edited by hand):
    # "Ice Spice de Fondo de Bikini y Patricio Estrella" ran off the shop card and the voice slot (2026-12-15)
    return SHORT_NAMES.get(n, n)


SHORT_NAMES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "short_names.json"), encoding="utf-8"))


def outfit_names(names, bundle):
    """Outfit names the way people say them inside a bundle (2026-12-16 long video): drop the repeated bundle name
    ('Sommerset amenaza triple' in 'Amenaza triple' -> 'Sommerset') and variants of a name already listed
    ('David Beckham, propietario del club' after 'David Beckham')."""
    tail, out = " " + bundle.lower(), []
    for n in names:
        if n.lower().endswith(tail) and len(n) > len(tail):
            n = n[:-len(tail)].strip()
        if any(n == o or n.startswith(o + ",") or n.startswith(o + " ") for o in out):
            continue
        out.append(n)
    return out


def lote_de(name, article=True):
    """'el lote de X', or 'el paquete X' when the name already says what it is ('Paquete Leyendas…').
    article=False gives the caption form: 'Lote de X' / 'Paquete X'."""
    if name.lower().startswith(("paquete ", "pack ", "conjunto ", "set ")):
        s = name[0].lower() + name[1:]
        return ("el " + s) if article else name[0].upper() + name[1:]
    return ("el lote de " + name) if article else ("Lote de " + name)


# ------------------------------------------------------------------ the script, written from today's data
def auto_lines(ep, seed, hook="greet"):
    rnd = random.Random(seed)
    pick = rnd.choice
    segs = ep["segments"]
    bundle = segs[0]
    if hook == "stat" and bundle["kind"] == "bundle":
        # shorter than "Hoy te puedes ahorrar … mira esto.", which ran 5.1 s in the 4.5 s slot (2026-12-27/28)
        first = f"¡Ojo! Hoy te ahorras {words_f(bundle['regular'] - bundle['price'])} monedas… mira."
    else:
        first = pick(["¡Qué onda, banda! Ya cambió la tienda… y hoy viene con todo.",
                      "¡Qué onda, banda! Ya está la tienda nueva… vamos a ver qué hay.",
                      "¡Qué onda! Nueva tienda… y hoy hay cosas que no te puedes perder."])
    lines = [dict(text=first)]
    og_seen = 0
    for s in segs:
        n = say(s["name"])
        caps = " ".join(c["text"] for c in s["captions"])
        p = words_f(s["price"])
        leaving = (s.get("badge") or {}).get("emoji") == "⏰"   # only the shop data's leave date may make her say "se va hoy"
        if s["kind"] == "bundle":
            lines.append(dict(text=f"Y {lote_de(n)}… ¡de {words_f(s['regular'])} a {p}! Una locura."))   # "El lote" at the start is often said "loto"
        elif "og ·" in caps:
            # several OG items in one shop: rotate the wording so no two OG lines sound the same
            og_n, og_seen = og_seen, og_seen + 1
            opts = [f"¡{n}! Un clásico del capítulo uno… ¡a {p} nomás!",
                    f"{n}, otro clásico… {p}.",
                    f"¡{n}! Del capítulo uno… {p}.",
                    f"{n}… de los clásicos, a {p}."]
            if leaving:
                opts = [f"¡{n}! Un clásico… y se va hoy.", f"{n}, otro clásico… y se va hoy."] + opts[2:]   # short: long names must fit ~4.5 s
            lines.append(dict(text=opts[og_n % len(opts)]))
        elif "llegó el" in caps and "se va" in caps:
            lines.append(dict(text=f"{n}: llegó ayer… y ya se va hoy."))
        elif "del capítulo" in caps:
            ch = caps.split("capítulo ")[1].split(",")[0]
            ch = words(ch) if ch.isdigit() else ch
            lines.append(dict(text=f"{n}, del capítulo {ch}… y se va hoy." if leaving else f"{n}, del capítulo {ch}… a {p}."))
        elif "se va" in caps:
            lines.append(dict(text=pick([f"{n}: se despide hoy… último chance.",
                                         f"{n}: se va hoy a las seis. ¡Apúrate!"])))
        elif "nuevo" in caps:
            lines.append(dict(text=pick([f"Nuevo en la tienda: {n}… por {p}.",
                                         f"Y acaba de llegar {n}… {p}."])))
        elif "llegó el" in caps:
            lines.append(dict(text=f"Desde ayer en la tienda: {n}… {p}."))
        else:
            lines.append(dict(text=f"{n}… {p}."))
    lines.append(dict(text="¿Y tú qué vas a comprar? Déjamelo en los comentarios… y si compras algo, usa el código BAD."))
    lines.append(dict(text="Pones be, a, de… le das aceptar… ¡y listo! ¡Nos vemos mañana!"))   # "be, a, de… aceptar" was heard "DEA"/"vea"
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("model"); ap.add_argument("shop")
    ap.add_argument("--hook", default="greet", choices=["greet", "stat"])
    ap.add_argument("--lines")
    a = ap.parse_args()
    ep = json.load(open(os.path.join(a.shop, "episode.json")))
    lines = json.load(open(a.lines)) if a.lines else auto_lines(ep, ep["date"], a.hook)
    assert len(lines) == len(STARTS), f"need {len(STARTS)} lines, got {len(lines)}"
    voice = json.load(open(os.path.join(BRAND, "voice", "voice.json")))

    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    model = Qwen3TTSModel.from_pretrained(a.model, device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    prompt = model.create_voice_clone_prompt(ref_audio=os.path.join(BRAND, "voice", voice["ref_audio"]),
                                             ref_text=voice["ref_text"])
    work = os.path.join(a.shop, "vo"); os.makedirs(work, exist_ok=True)
    SR = 48000
    track = np.zeros(int((END + 0.5) * SR), dtype=np.float32)
    report = []
    for i, ln in enumerate(lines):
        start = STARTS[i]
        budget = (STARTS[i + 1] if i + 1 < len(STARTS) else END) - start - LEAD - TAIL
        best = None
        for attempt in range(3):
            torch.manual_seed(voice.get("seed", 7) + attempt)
            t = time.time()
            wavs, sr = model.generate_voice_clone(text=ln["text"], language="Spanish", voice_clone_prompt=prompt)
            w = wavs[0]
            idx = np.where(np.abs(w) > 0.01)[0]
            if len(idx): w = w[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            dur = len(w) / sr
            print(f"line {i}: {dur:.2f}s (slot {budget:.2f}s) take {attempt+1} in {time.time()-t:.0f}s", flush=True)
            if best is None or (dur <= budget * MAX_SPEEDUP and (best[1] > budget * MAX_SPEEDUP or abs(dur - budget * .9) < abs(best[1] - budget * .9))):
                best = (w, dur, sr)
            if dur <= budget: break
        w, dur, sr = best
        raw = os.path.join(work, f"{i:02d}_raw.wav"); sf.write(raw, w, sr)
        fit = os.path.join(work, f"{i:02d}.wav")
        speed = max(1.0, dur / budget)
        status = "OK" if speed <= MAX_SPEEDUP else "TOO_LONG"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                        f"atempo={min(speed, MAX_SPEEDUP):.3f},aresample={SR}", "-ac", "1", fit], check=True)
        y, _ = sf.read(fit, dtype="float32")
        at = int((start + LEAD) * SR)
        y = y[: max(0, len(track) - at)]
        track[at: at + len(y)] += y
        report.append(dict(i=i, text=ln["text"], seconds=round(dur, 2), slot=round(budget, 2), speed=round(speed, 3), status=status))
    sf.write(os.path.join(work, "voice.wav"), track[: int(END * SR)], SR)
    json.dump(dict(hook=a.hook, voice=voice["name"], lines=report), open(os.path.join(work, "lines.json"), "w"),
              ensure_ascii=False, indent=1)
    bad = [r for r in report if r["status"] != "OK"]
    print("VOICE", "OK" if not bad else f"TOO_LONG lines {[r['i'] for r in bad]}")


if __name__ == "__main__":
    main()

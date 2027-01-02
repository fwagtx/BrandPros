"""Re-voice only some lines of a shop video (same voz-3 take logic as voice.py), then rebuild vo/voice.wav from every
vo/NN.wav and update vo/lines.json. A one-line fix takes ~1 min instead of re-voicing all 12 lines (~5 min).

    python3 revoice_lines.py <model_dir> <shop_dir> '{"5": "Desde ayer en la tienda: Conductor… por quinientas."}'

Give the line new wording: the seeds are fixed, so the same text gives the same take.
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import voice as V  # noqa: E402


def main(model_dir, shop, new):
    new = {int(k): t for k, t in json.loads(new).items()}
    work = os.path.join(shop, "vo")
    meta = json.load(open(os.path.join(work, "lines.json")))
    vj = json.load(open(os.path.join(V.BRAND, "voice", "voice.json")))
    import torch
    from qwen_tts import Qwen3TTSModel
    torch.set_num_threads(os.cpu_count())
    model = Qwen3TTSModel.from_pretrained(model_dir, device_map="cpu", dtype=torch.float32, attn_implementation="sdpa")
    prompt = model.create_voice_clone_prompt(ref_audio=os.path.join(V.BRAND, "voice", vj["ref_audio"]), ref_text=vj["ref_text"])
    SR = 48000
    for i, text in new.items():
        start = V.STARTS[i]
        budget = (V.STARTS[i + 1] if i + 1 < len(V.STARTS) else V.END) - start - V.LEAD - V.TAIL
        best = None
        for attempt in range(3):
            torch.manual_seed(vj.get("seed", 7) + attempt)
            # Apply the respellings like voice.py does (2027-01-02: without this, "Hazbin" stayed "Aspin" on a fix).
            wavs, sr = model.generate_voice_clone(text=V.say(text), language="Spanish", voice_clone_prompt=prompt)
            w = wavs[0]
            idx = np.where(np.abs(w) > 0.01)[0]
            if len(idx): w = w[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            dur = len(w) / sr
            print(f"line {i}: {dur:.2f}s (slot {budget:.2f}s) take {attempt+1}", flush=True)
            if best is None or (dur <= budget * V.MAX_SPEEDUP and (best[1] > budget * V.MAX_SPEEDUP or abs(dur - budget * .9) < abs(best[1] - budget * .9))):
                best = (w, dur, sr)
            if dur <= budget: break
        w, dur, sr = best
        raw = os.path.join(work, f"{i:02d}_raw.wav"); sf.write(raw, w, sr)
        speed = max(1.0, dur / budget)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={min(speed, V.MAX_SPEEDUP):.3f},aresample={SR}",
                        "-ac", "1", os.path.join(work, f"{i:02d}.wav")], check=True)
        meta["lines"][i].update(text=text, seconds=round(dur, 2), slot=round(budget, 2), speed=round(speed, 3),
                                status="OK" if speed <= V.MAX_SPEEDUP else "TOO_LONG")
    track = np.zeros(int((V.END + 0.5) * SR), dtype=np.float32)
    for i in range(len(V.STARTS)):
        y, _ = sf.read(os.path.join(work, f"{i:02d}.wav"), dtype="float32")
        at = int((V.STARTS[i] + V.LEAD) * SR)
        y = y[: max(0, len(track) - at)]
        track[at: at + len(y)] += y
    sf.write(os.path.join(work, "voice.wav"), track[: int(V.END * SR)], SR)
    json.dump(meta, open(os.path.join(work, "lines.json"), "w"), ensure_ascii=False, indent=1)
    bad = [r["i"] for r in meta["lines"] if r["status"] != "OK"]
    print("VOICE", "OK" if not bad else f"TOO_LONG lines {bad}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])

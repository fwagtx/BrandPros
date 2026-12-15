"""Art fixes for shop images.

center_alpha: bundle renders don't always fill their transparent square.
- Kung Fu Panda (2026-12-13): full width but only rows 95-916 of 2048, so the card showed the art at the top and an
  empty half under it. The art is moved to the middle.
- Ice Spice y Patricio Estrella (2026-12-15): 44% wide x 61% tall in the middle, so the art looked tiny on the card.
  When the art fills less than `small` of the square in both directions, it is scaled up to fill `fill` of it.
The canvas size stays the same, so every layout that expects a square bundle image still works. Art that already fills
the square and is centred, or an image with no transparency, is left alone.
"""
from PIL import Image


def center_alpha(path, tol=0.04, small=0.8, fill=0.92):
    im = Image.open(path)
    if im.mode not in ("RGBA", "LA", "P") or (im.mode == "P" and "transparency" not in im.info):
        return False
    im = im.convert("RGBA")
    box = im.getchannel("A").getbbox()
    if not box:
        return False
    w, h = im.size
    bw, bh = box[2] - box[0], box[3] - box[1]
    art = im.crop(box)
    if max(bw / w, bh / h) < small:
        k = fill * min(w / bw, h / bh)
        art = art.resize((round(bw * k), round(bh * k)), Image.LANCZOS)
        x = (w - art.width) // 2
    else:
        if abs(box[1] - (h - box[3])) <= tol * h:
            return False
        x = box[0]
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(art, (x, (h - art.height) // 2))
    out.save(path)
    return True

"""Art fixes for shop images.

center_alpha: some bundle renders put the art in the top half of a transparent square
(Kung Fu Panda, 2026-12-13: rows 95-916 of 2048), so the card shows the art at the top and an
empty half below it. Move the visible art to the middle of the same canvas. The size stays the
same, so every layout that expects a square bundle image still works. Images with art that is
already centred, or with no transparency, are left alone.
"""
from PIL import Image


def center_alpha(path, tol=0.04):
    im = Image.open(path)
    if im.mode not in ("RGBA", "LA", "P") or (im.mode == "P" and "transparency" not in im.info):
        return False
    im = im.convert("RGBA")
    box = im.getchannel("A").getbbox()
    if not box:
        return False
    w, h = im.size
    top, bottom = box[1], h - box[3]
    if abs(top - bottom) <= tol * h:
        return False
    art = im.crop(box)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(art, (box[0], (h - art.height) // 2))
    out.save(path)
    return True

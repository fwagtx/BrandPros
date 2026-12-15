// Fit transparent bundle art into a card by its visible pixels, not by its square canvas.
// Sizing the square by width cut the head off tall art in landscape cards (Ice Spice y Patricio Estrella, 2026-12-15).
// fitStyle(file, W, H) -> inline CSS (percentages of the card) for an <img> inside a W x H card, or null if the art can't be read.
const path = require('path'), {execFileSync} = require('child_process');

function artBox(file) {
  return JSON.parse(execFileSync('python3', ['-I', '-c',
    'import sys,json;from PIL import Image;im=Image.open(sys.argv[1]).convert("RGBA");print(json.dumps([*im.size,*im.getchannel("A").getbbox()]))',
    path.resolve(file)]).toString());
}

function fitStyle(file, W, H, fw = 0.94, fh = 0.92) {
  try {
    const [w, , l, t, r, b] = artBox(file);
    const k = Math.min(fw * W / (r - l), fh * H / (b - t));
    // percentages of the card, so a card that shrinks (the spot's detail scene) keeps the art in place
    const pc = x => `${(100 * x).toFixed(2)}%`;
    return `position:absolute;transform:none;width:${pc(w * k / W)};left:${pc((W / 2 - (l + r) / 2 * k) / W)};top:${pc((H / 2 - (t + b) / 2 * k) / H)}`;
  } catch (e) { return null; }
}

module.exports = {artBox, fitStyle};

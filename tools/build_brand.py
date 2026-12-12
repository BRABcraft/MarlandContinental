# Builds every Marland Continental logo file from the full-color source logo.
#   python tools/build_brand.py [source-image] [output-folder]
# Defaults: tools/brand-source/marland-logo.webp -> assets/img/brand/
# Writes logo-horizontal.png (navy + gold, for light backgrounds),
# logo-horizontal-light.png (white + gold, for dark backgrounds), logo-mark.png,
# logo-stacked.png, favicon.png, apple-touch-icon.png and og-image.png (1200x630 share card).
import sys, pathlib
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parent.parent
src = sys.argv[1] if len(sys.argv) > 1 else ROOT / "tools/brand-source/marland-logo.webp"
out = sys.argv[2] if len(sys.argv) > 2 else ROOT / "assets/img/brand"
im = Image.open(src).convert("RGBA")
px = im.load()
W, H = im.size
for y in range(H):
    for x in range(W):
        r, g, b, a = px[x, y]
        if a < 10: px[x, y] = (0, 0, 0, 0)
im = im.crop(im.getchannel("A").getbbox())
W, H = im.size
# find empty column gap between mark and wordmark
a = im.getchannel("A")
cols = [any(a.getpixel((x, y)) for y in range(H)) for x in range(W)]
gap_start = next(x for x in range(50, W) if not cols[x])
gap_end = next(x for x in range(gap_start, W) if cols[x])
print("size", im.size, "gap", gap_start, gap_end)

def lighten(img):
    img = img.copy(); p = img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, al = p[x, y]
            if al and b > r:  # navy/blue -> white, gold stays
                p[x, y] = (255, 255, 255, al)
    return img

def fit_w(img, w):
    return img.resize((w, round(img.size[1] * w / img.size[0])), Image.LANCZOS)

pad = 4
full = Image.new("RGBA", (W + 2 * pad, H + 2 * pad)); full.paste(im, (pad, pad))
h = fit_w(full, 1000); h.save(f"{out}/logo-horizontal.png", optimize=True); print("horizontal", h.size)
lighten(h).save(f"{out}/logo-horizontal-light.png", optimize=True)

mark = im.crop((0, 0, gap_start, H)); mark = mark.crop(mark.getchannel("A").getbbox())
word = im.crop((gap_end, 0, W, H)); word = word.crop(word.getchannel("A").getbbox())
mw, mh = mark.size
side = int(max(mw, mh) * 1.08)
sq = Image.new("RGBA", (side, side)); sq.paste(mark, ((side - mw) // 2, (side - mh) // 2))
sq.resize((64, 64), Image.LANCZOS).save(f"{out}/favicon.png", optimize=True)
sq.resize((180, 180), Image.LANCZOS).save(f"{out}/apple-touch-icon.png", optimize=True)
sq.resize((512, 512), Image.LANCZOS).save(f"{out}/logo-mark.png", optimize=True)

# stacked: mark centered over wordmark
word_s = fit_w(word, 900)
mark_s = mark.resize((round(mw * 330 / mh), 330), Image.LANCZOS)
gap = 50; m = 40
SW = max(word_s.size[0], mark_s.size[0]) + 2 * m
SH = mark_s.size[1] + gap + word_s.size[1] + 2 * m
st = Image.new("RGBA", (SW, SH))
st.paste(mark_s, ((SW - mark_s.size[0]) // 2, m), mark_s)
st.paste(word_s, ((SW - word_s.size[0]) // 2, m + mark_s.size[1] + gap), word_s)
st.save(f"{out}/logo-stacked.png", optimize=True); print("stacked", st.size)
# social share card (og:image): stacked logo on white, 1200x630
og = Image.new("RGB", (1200, 630), (255, 255, 255))
s = st.resize((round(SW * 540 / SH), 540), Image.LANCZOS)
og.paste(s, ((1200 - s.size[0]) // 2, 45), s)
og.save(f"{out}/og-image.png", optimize=True)

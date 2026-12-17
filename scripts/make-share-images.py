"""Build current/og.jpg (1200x630 link preview) from the gate art, plus the seal favicons.
No names in the image, so it doesn't need rebuilding when config.js changes.
Run from the repo root: python3 scripts/make-share-images.py"""
from PIL import Image, ImageDraw, ImageFilter

W, H, IMG = 1200, 630, "current/img"
half = W // 2
l, r = Image.open(f"{IMG}/door-l.webp").convert("RGB"), Image.open(f"{IMG}/door-r.webp").convert("RGB")
s = half / l.width                                   # cover each half's width
dh = round(l.height * s)
top = (dh - H) // 2                                  # vertical center, like the gate
og = Image.new("RGB", (W, H))
for im, x in ((l, 0), (r, half)):
    og.paste(im.resize((half, dh), Image.LANCZOS).crop((0, top, half, top + H)), (x, 0))

# Same dark seam shadow and center glow as the gate (.door::after, .vig)
shade = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(shade)
for i in range(int(half * .3)):                      # last 30% of each door darkens toward the seam
    a = round(.28 * 255 * i / (half * .3))
    d.line([(half - int(half * .3) + i, 0), (half - int(half * .3) + i, H)], fill=a)
    d.line([(half + int(half * .3) - i, 0), (half + int(half * .3) - i, H)], fill=a)
og.paste(Image.new("RGB", (W, H), (60, 38, 20)), mask=shade)
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).ellipse([half - 230, H // 2 - 230, half + 230, H // 2 + 230], fill=round(.35 * 255))
og.paste(Image.new("RGB", (W, H), (43, 29, 18)), mask=vig.filter(ImageFilter.GaussianBlur(70)))

seal = Image.open(f"{IMG}/seal.webp").convert("RGBA").resize((230, 230), Image.LANCZOS)
sx, sy = half - 115, H // 2 - 115
shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
shadow.paste((30, 18, 8, 128), (sx, sy + 18), seal.getchannel("A"))   # drop-shadow(0 10px 18px rgba(30,18,8,.5))
og.paste(shadow.filter(ImageFilter.GaussianBlur(16)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(16)))
og.paste(seal, (sx, sy), seal)
og.save("current/og.jpg", quality=84, optimize=True, progressive=True)
print("current/og.jpg", og.size)

# Favicons from the seal: 32px transparent PNG, 180px apple-touch icon on the page cream (iOS turns transparency black)
seal = Image.open(f"{IMG}/seal.webp").convert("RGBA")
seal = seal.crop(seal.getchannel("A").getbbox())
seal.resize((32, 32), Image.LANCZOS).save("current/favicon-32.png", optimize=True)
touch = Image.new("RGBA", (180, 180), (251, 246, 236, 255))
s = seal.resize((150, 150), Image.LANCZOS)
touch.paste(s, (15, 15), s)
touch.convert("RGB").save("current/apple-touch-icon.png", optimize=True)
print("current/favicon-32.png, current/apple-touch-icon.png")

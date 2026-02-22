#!/usr/bin/env python3
"""Generate 16x16 PNG icons for Elite Dangerous celestial body types. v2"""

import math
from PIL import Image, ImageDraw, ImageChops
import os

OUT_DIR = "/home/szumak/Projects/EDMC/plugins/edmc_disco2/gfx"

def make_star_icon(color, rays=True, ring_color=None, scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.32)
    if rays:
        ray_len = int(S * 0.44)
        for angle in (0, 45, 90, 135):
            rad = math.radians(angle)
            x2 = cx + int(math.cos(rad) * ray_len)
            y2 = cy + int(math.sin(rad) * ray_len)
            x4 = cx - int(math.cos(rad) * ray_len)
            y4 = cy - int(math.sin(rad) * ray_len)
            draw.line([(x2, y2), (x4, y4)], fill=color+(180,), width=max(1, scale))
    glow_r = r + scale * 2
    draw.ellipse([cx-glow_r, cy-glow_r, cx+glow_r, cy+glow_r], fill=color+(60,))
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color+(255,))
    hr = max(1, r//3)
    hoff = -r//4
    draw.ellipse([cx+hoff-hr, cy+hoff-hr, cx+hoff+hr, cy+hoff+hr], fill=(255,255,255,90))
    if ring_color:
        rr = int(S * 0.46)
        draw.arc([cx-rr, cy-rr, cx+rr, cy+rr], 0, 360, fill=ring_color+(220,), width=max(2, scale))
    return img.resize((16, 16), Image.LANCZOS)


def make_planet_icon(color, bands=None, icy=False, atm_color=None, scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.38)

    if atm_color:
        for i in range(3, 0, -1):
            ar = r + scale * i
            draw.ellipse([cx-ar, cy-ar, cx+ar, cy+ar], fill=atm_color+(30,))

    # Main disk
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color+(255,))

    if bands:
        # Build ellipse alpha mask once
        ellipse_mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(ellipse_mask).ellipse([cx-r, cy-r, cx+r, cy+r], fill=255)

        for bcolor, bpos, bwidth in bands:
            by = cy + int(bpos * r)
            bh = max(scale, int(bwidth * r))

            # Draw band rectangle on transparent image
            band_img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            ImageDraw.Draw(band_img).rectangle(
                [cx-r, by-bh, cx+r, by+bh], fill=bcolor+(180,))

            # Clip band to ellipse: multiply alpha by ellipse mask
            r_ch, g_ch, b_ch, a_ch = band_img.split()
            a_ch = ImageChops.multiply(a_ch, ellipse_mask)
            band_img = Image.merge("RGBA", (r_ch, g_ch, b_ch, a_ch))

            img = Image.alpha_composite(img, band_img)

        draw = ImageDraw.Draw(img)

    if icy:
        draw = ImageDraw.Draw(img)
        for dx, dy in [(-r//3, -r//4), (r//4, r//5), (-r//5, r//3), (r//3, -r//5)]:
            pr = max(scale, r//5)
            draw.ellipse([cx+dx-pr, cy+dy-pr, cx+dx+pr, cy+dy+pr],
                         fill=(255,255,255,50))

    # Highlight
    draw = ImageDraw.Draw(img)
    hr = max(1, r//3)
    hoff = -r//4
    draw.ellipse([cx+hoff-hr, cy+hoff-hr, cx+hoff+hr, cy+hoff+hr],
                 fill=(255,255,255,80))
    return img.resize((16, 16), Image.LANCZOS)


def make_belt_icon(color, scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.40)
    draw.arc([cx-r, cy-int(r*0.4), cx+r, cy+int(r*0.4)], -30, 210,
             fill=color+(220,), width=max(3, scale*2))
    for angle_deg in range(-20, 200, 25):
        rad = math.radians(angle_deg)
        px = cx + int(math.cos(rad) * r)
        py = cy + int(math.sin(rad) * int(r*0.4))
        ds = max(1, scale)
        draw.ellipse([px-ds, py-ds, px+ds, py+ds], fill=color+(200,))
    return img.resize((16, 16), Image.LANCZOS)


def make_blackhole_icon(scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.22)
    for i in range(5, 0, -1):
        ar = int(S * (0.40 + i * 0.03))
        alpha = 40 + i * 15
        draw.ellipse([cx-ar, cy-int(ar*0.35), cx+ar, cy+int(ar*0.35)],
                     outline=(255, 140, 20, alpha), width=max(1, scale))
    gr = int(S * 0.38)
    draw.ellipse([cx-gr, cy-int(gr*0.35), cx+gr, cy+int(gr*0.35)],
                 fill=(255, 120, 0, 100))
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(0, 0, 0, 255))
    draw.ellipse([cx-r-scale, cy-r-scale, cx+r+scale, cy+r+scale],
                 outline=(255, 200, 100, 200), width=max(1, scale))
    return img.resize((16, 16), Image.LANCZOS)


def make_neutron_icon(scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.18)
    jet_len = int(S * 0.46)
    draw.line([(cx, cy-jet_len), (cx, cy+jet_len)],
              fill=(200, 240, 255, 200), width=max(2, scale))
    draw.ellipse([cx-r*2, cy-r*2, cx+r*2, cy+r*2], fill=(100, 200, 255, 60))
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(220, 240, 255, 255))
    return img.resize((16, 16), Image.LANCZOS)


def make_wd_icon(scale=2):
    S = 16 * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx = cy = S // 2
    r = int(S * 0.20)
    for i in range(4, 0, -1):
        gr = r + i * scale * 2
        draw.ellipse([cx-gr, cy-gr, cx+gr, cy+gr], fill=(220, 230, 255, 25))
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(235, 240, 255, 255))
    draw.ellipse([cx-r//2, cy-r//2, cx+r//2, cy+r//2], fill=(255, 255, 255, 255))
    return img.resize((16, 16), Image.LANCZOS)


def save(img, name):
    path = os.path.join(OUT_DIR, name)
    img.save(path, "PNG")
    print(f"  {name}")


# Star spectral colors
SC = {
    "O":   (130, 170, 255), "B":   (170, 200, 255), "A":   (220, 225, 255),
    "F":   (255, 248, 210), "G":   (255, 220, 80),  "K":   (255, 160, 50),
    "M":   (255, 90,  30),  "L":   (160, 50,  10),  "T":   (90,  30,  5),
    "Y":   (60,  35,  15),  "TTS": (255, 190, 90),  "AeBe":(190, 215, 255),
    "WR":  (100, 255, 140), "C":   (230, 110, 30),  "S":   (200, 120, 60),
    "WD":  (210, 225, 255), "RG":  (255, 70,  20),  "RSG": (230, 50,  10),
    "BSG": (160, 195, 255), "FSG": (245, 245, 200), "YSG": (255, 200, 60),
    "OG":  (255, 145, 40),
}

print("Generating star icons...")
for fname, key in [
    ("o","O"),("b","B"),("a","A"),("f","F"),("g","G"),
    ("k","K"),("m","M"),("l","L"),("t","T"),("y","Y"),
    ("tts","TTS"),("aebe","AeBe"),("wr","WR"),("c","C"),("s","S"),
]:
    save(make_star_icon(SC[key]), f"star-{fname}-16.png")

for fname, key in [
    ("rg","RG"),("rsg","RSG"),("bsg","BSG"),
    ("fsg","FSG"),("ysg","YSG"),("og","OG"),
]:
    c = SC[key]
    rc = tuple(int(x*0.7) for x in c)
    save(make_star_icon(c, rays=True, ring_color=rc), f"star-{fname}-16.png")

save(make_neutron_icon(),    "neutron-new-16.png")
save(make_blackhole_icon(),  "blackhole-new-16.png")
save(make_wd_icon(),         "star-wd-16.png")
save(make_blackhole_icon(),  "blackhole-sm-16.png")

print("Generating planet icons...")
for fname, color, bands, icy, atm in [
    ("planet-metal-rich-16.png",     (140,130,120), None,  False, None),
    ("planet-hmc-16.png",            (115,105, 90), None,  False, None),
    ("planet-rocky-new-16.png",      (120,112,100), None,  False, None),
    ("planet-icy-16.png",            (175,210,235), None,  True,  None),
    ("planet-rocky-ice-16.png",      (140,155,170), None,  True,  None),
    ("planet-earthlike-new-16.png",  ( 45,150, 75), None,  False, (100,180,255)),
    ("planet-water-16.png",          ( 40,110,200), None,  False, (100,160,255)),
    ("planet-ammonia-16.png",        (200,160, 50), None,  False, (220,180, 80)),
    ("planet-water-giant-16.png",    ( 25, 70,190),
        [((20,55,165), 0.25, 0.10)], False, (80,130,220)),
]:
    save(make_planet_icon(color, bands=bands, icy=icy, atm_color=atm), fname)

for fname, color, bands in [
    ("gassy-1-16.png", (215,205,180),
        [((195,188,160), 0.3,0.12), ((200,193,165),-0.3,0.12)]),
    ("gassy-2-16.png", (145,175,200),
        [((120,155,185), 0.25,0.10), ((130,162,190),-0.25,0.10)]),
    ("gassy-3-16.png", (190,150,110),
        [((160,125, 90), 0.3,0.12), ((175,138,100),-0.2,0.10)]),
    ("gassy-4-16.png", (195, 90, 50),
        [((160, 70, 35), 0.3,0.12), ((180, 80, 42),-0.25,0.10)]),
    ("gassy-5-16.png", ( 85, 55, 30),
        [((70, 42, 20), 0.3,0.12), ((78, 48, 25),-0.25,0.10)]),
    ("gassy-water-life-16.png",    ( 50,175,155), [((35,150,135), 0.3,0.12)]),
    ("gassy-ammonia-life-16.png",  (195,155, 55), [((170,130, 40), 0.3,0.12)]),
    ("gassy-helium-rich-16.png",   (185,200,215), [((165,180,200), 0.25,0.10)]),
    ("gassy-helium-16.png",        (205,215,225), [((185,198,210), 0.25,0.10)]),
]:
    save(make_planet_icon(color, bands=bands), fname)

save(make_belt_icon((170,155,135)), "belt-new-16.png")
print("Done!")

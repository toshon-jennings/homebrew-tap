#!/usr/bin/env python3
"""Render the homebrew-tap GitHub social preview (1280x640 PNG).

Editable source for docs/og-image.png. Re-run after changing copy or colours:
    python3 docs/og-image/render.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"
ROOT = Path(__file__).resolve().parents[2]
MONO = "/System/Library/Fonts/SFNSMono.ttf"
SANS = "/System/Library/Fonts/SFNS.ttf"
SERIF = "/System/Library/Fonts/NewYork.ttf"
COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"


def font(size, weight="Regular", path=MONO):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_rgba(img, path, box, mode="fit", radius=0):
    im = Image.open(path).convert("RGBA")
    bx1, by1, bx2, by2 = box
    bw, bh = bx2 - bx1, by2 - by1
    if mode == "stretch":
        im = im.resize((bw, bh), Image.LANCZOS)
    else:
        s = min(bw / im.width, bh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        bx1 += (bw - im.width) // 2
        by1 += (bh - im.height) // 2
    if radius:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
        im.putalpha(mask)
    img.paste(im, (int(bx1), int(by1)), im)
    return (int(bx1), int(by1), int(bx1 + im.width), int(by1 + im.height))


def save(img):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")

def main():
    BG, PANEL, LINE, CREAM, DIM = "#1A1109", "#27190E", "#4A3320", "#F6E9D0", "#B79E7E"
    AMBER, GOLD, FOAM, GREEN = "#F6B23E", "#FFD27D", "#FFF7E8", "#8FCF9F"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((64, 38), "homebrew-tap", font=font(76, "Heavy", SANS), fill=CREAM)
    d.text((68, 132), "Toshon Jennings\u2019 tools, poured through Homebrew.", font=font(31, "Medium", SERIF), fill="#D9C4A4")

    # install command panel top-right
    cmd = "$ brew tap toshon-jennings/tap"
    cf = font(22, "Semibold")
    cw = tw(d, cmd, cf) + 44
    rr(d, (1216 - cw, 60, 1216, 112), 14, fill=PANEL, outline=LINE, width=2)
    d.text((1216 - cw + 22, 71), "$", font=cf, fill=AMBER)
    d.text((1216 - cw + 42, 71), cmd[2:], font=cf, fill=CREAM)

    # ---- six taps -------------------------------------------------------
    taps = [
        ("01", "fmk-toolbox", "CASK", ["menu bar app for", "daily tools & links"], AMBER),
        ("02", "oc-rig", "CASK", ["OpenCode desktop", "fork + panels"], GOLD),
        ("03", "open-anyway", "FORMULA", ["open Gatekeeper-", "blocked Mac apps"], AMBER),
        ("04", "cleanmac", "FORMULA", ["developer cache", "cleanup for macOS"], GOLD),
        ("05", "github-overview", "FORMULA", ["local repo health", "dashboard"], AMBER),
        ("06", "eink", "FORMULA", ["reversible E-Ink", "mode for macOS"], GOLD),
    ]
    card_w, gap = 176, 13
    x = 64
    for num, name, kind, desc, accent in taps:
        y1, y2 = 232, 574
        rr(d, (x, y1, x + card_w, y2), 16, fill=PANEL, outline=LINE, width=2)
        # little tap handle
        rr(d, (x + card_w // 2 - 13, y1 - 18, x + card_w // 2 + 13, y1 + 58), 12, fill=accent, outline="#1A1109", width=2)
        d.ellipse((x + card_w // 2 - 11, y1 - 30, x + card_w // 2 + 11, y1 - 8), fill=CREAM, outline=LINE, width=2)
        d.text((x + 16, y1 + 20), num, font=font(20, "Bold"), fill="#7E6447")
        # type chip
        kw = tw(d, kind, font(15, "Bold")) + 18
        rr(d, (x + card_w - 14 - kw, y1 + 18, x + card_w - 14, y1 + 44), 13, fill="#1A1109", outline=LINE, width=1)
        d.text((x + card_w - 14 - kw + 9, y1 + 22), kind, font=font(15, "Bold"), fill=GREEN if kind == "FORMULA" else AMBER)

        # centered name (may wrap)
        nf = font(22, "Bold")
        ny = y1 + 118
        words = name.split("-")
        if tw(d, name, nf) <= card_w - 24:
            d.text((x + card_w // 2, ny), name, font=nf, fill=CREAM, anchor="ma")
            ny += 36
        else:
            # split at a hyphen nearest the middle
            cut = 1
            best = 1e9
            for i in range(1, len(words)):
                a, b = "-".join(words[:i]), "-".join(words[i:])
                diff = abs(tw(d, a + "-", nf) - tw(d, b, nf))
                if diff < best:
                    best, cut = diff, i
            a, b = "-".join(words[:cut]) + "-", "-".join(words[cut:])
            d.text((x + card_w // 2, ny), a, font=nf, fill=CREAM, anchor="ma")
            d.text((x + card_w // 2, ny + 28), b, font=nf, fill=CREAM, anchor="ma")
            ny += 70

        d.line((x + 24, ny + 6, x + card_w - 24, ny + 6), fill=LINE, width=1)
        df = font(18, "Medium", SANS)
        dy = ny + 26
        for line in desc:
            d.text((x + card_w // 2, dy), line, font=df, fill=DIM, anchor="ma")
            dy += 25
        x += card_w + gap

    # footer
    d.text((64, 598), "brew install --cask fmk-toolbox oc-rig", font=font(20), fill=AMBER)
    d.text((1216, 598), "brew install open-anyway cleanmac github-overview eink", font=font(20), fill=DIM, anchor="ra")
    save(img)


if __name__ == "__main__":
    main()

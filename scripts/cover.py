"""9:16 Douyin cover: the four-power occupation map from the film, with title and subtitle."""
import importlib
import math
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import src.render as R

R.FILM = "japan"
R.S = importlib.import_module("src.scenes_japan")
R.K = 2
R.Z = R.S.UI_ZOOM
R.UK = R.K * R.Z
R.UW, R.UH = R.W / R.Z, R.H / R.Z

OW, OH = 1080, 1920
T = 172.0
LON = 137.6
WIDTH = 86.0


def F(kind, size):
    files = {"serif": "NotoSerifSC-Bold.otf", "sans": "NotoSansSC-Regular.otf", "sans_m": "NotoSansSC-Medium.otf"}
    return ImageFont.truetype(str(R.FONTS / files[kind]), size)


def main(out):
    tl = R.Timeline()
    rr = R.Renderer(tl)
    _, sh = tl.shot_at(T)
    vh = WIDTH * 9 / 16
    lo, hi = R.merc(31.0), R.merc(45.5)
    my = (lo + hi) / 2 + 0.09 * vh
    v = R.View((LON, my, math.log(WIDTH)))
    img = rr.draw_map(T, v, dict(sh, labels=[], units=[], fleets=[]), T - sh["start"])
    img = ImageChops.multiply(img, rr.shade).convert("RGB")
    fw, fh = img.size
    cw = round(fh * OW / OH)
    x0 = (fw - cw) // 2
    img = img.crop((x0, 0, x0 + cw, fh)).resize((OW, OH), Image.LANCZOS)
    s = OW / cw

    def at(lon, lat):
        x, y = v.ll(lon, lat)
        return (x * R.K - x0) * s, y * R.K * s

    shade = Image.new("L", (OW, OH))
    sd = ImageDraw.Draw(shade)
    for y in range(OH):
        top = max(0.0, 1 - y / 900) ** 1.4 * 235
        bot = max(0.0, (y - 1380) / 540) ** 1.5 * 230
        sd.line((0, y, OW, y), fill=int(min(240, top + bot)))
    img = Image.composite(Image.new("RGB", (OW, OH), (6, 7, 10)), img, shade)

    ov = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    cream, red = R.CREAM, R.RED_TAG

    zones = [("苏联占领区", "SU", 143.4, 41.9), ("美国占领区", "US", 137.4, 36.9), ("英国占领区", "UK", 130.2, 32.3),
             ("中国占领区", "CHINA", 133.6, 33.75)]
    fz = F("sans_m", 34)
    for name, fac, lon, lat in zones:
        x, y = at(lon, lat)
        col = R.S.FACTIONS[fac][1] or R.S.FACTIONS[fac][0]
        tw = d.textlength(name, font=fz)
        box = (x - tw / 2 - 16, y - 24, x + tw / 2 + 16, y + 24)
        d.rectangle((box[0] + 4, box[1] + 5, box[2] + 4, box[3] + 5), fill=(0, 0, 0, 120))
        d.rectangle(box, fill=(10, 12, 16, 225), outline=(*col, 255), width=2)
        d.rectangle((box[0], box[1], box[0] + 6, box[3]), fill=(*col, 255))
        d.text((x + 3, y), name, font=fz, fill=(245, 242, 232, 255), anchor="mm")
    tx, ty = at(139.75, 35.69)
    d.ellipse((tx - 9, ty - 9, tx + 9, ty + 9), outline=(*cream, 255), width=3)
    d.ellipse((tx - 4, ty - 4, tx + 4, ty + 4), fill=(*cream, 255))
    lx, ly = tx + 70, ty + 66
    d.line((tx + 7, ty + 7, lx - 6, ly - 10), fill=(*cream, 230), width=2)
    ft = F("sans_m", 26)
    d.text((lx, ly), "东京 · 四国共管", font=ft, fill=(*cream, 255), anchor="lm", stroke_width=3, stroke_fill=(8, 8, 10, 230))

    fk = F("sans_m", 28)
    d.text((OW / 2, 250), "架空历史  ·  ALT HISTORY", font=fk, fill=(*red, 255), anchor="mm")
    d.line((OW / 2 - 300, 290, OW / 2 + 300, 290), fill=(*red, 160), width=2)
    f1, f2 = F("serif", 168), F("serif", 128)
    for text_, f, y in (("假如日本", f1, 410), ("没有无条件投降", f2, 580)):
        d.text((OW / 2 + 6, y + 8), text_, font=f, fill=(0, 0, 0, 170), anchor="mm")
        d.text((OW / 2, y), text_, font=f, fill=(*cream, 255), anchor="mm", stroke_width=2, stroke_fill=(20, 16, 10, 255))
    fs = F("sans_m", 44)
    sub = R.S.TITLE_SUB
    sw = d.textlength(sub, font=fs)
    d.rectangle((OW / 2 - sw / 2 - 26, 680, OW / 2 + sw / 2 + 26, 752), fill=(120, 20, 22, 235))
    d.text((OW / 2, 716), sub, font=fs, fill=(255, 238, 228, 255), anchor="mm")
    fd = F("sans_m", 34)
    d.text((700, 1400), "1945.08.15 — 1946.03.10", font=fd, fill=(*cream, 255), anchor="mm",
           stroke_width=3, stroke_fill=(8, 8, 10, 230))
    d.text((700, 1450), "多出来的 207 天", font=F("sans_m", 30), fill=(230, 214, 190, 255), anchor="mm",
           stroke_width=3, stroke_fill=(8, 8, 10, 230))

    img = img.convert("RGBA")
    img.alpha_composite(ov)
    img.convert("RGB").save(out, optimize=True)
    print(out, img.size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "build/cover_9x16.png")

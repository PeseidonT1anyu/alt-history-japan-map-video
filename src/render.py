import argparse
import json
import math
import multiprocessing as mp
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union

from . import audio
from .scenes import FACTIONS, INITIAL, LEGEND, SCENES, TITLE

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
W, H, FPS = 1080, 1920, 30
CJK_FONT = "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"
SYM_FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

OCEAN = (13, 26, 46)
GRID = (22, 42, 68)
BORDER = (16, 20, 28)
GOLD = (255, 206, 72)
COLOR_FADE = 0.9
CAM_MOVE = 1.6
DRIFT = 0.06


def merc(lat):
    lat = max(-82.0, min(84.0, lat))
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(a, b, t):
    return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))


@lru_cache(maxsize=None)
def font(size, sym=False):
    return ImageFont.truetype(SYM_FONT if sym else CJK_FONT, size)


# ---------------------------------------------------------------- geometry

def load_countries():
    data = json.loads((ROOT / "data" / "countries.geojson").read_text())
    countries = []
    for f in data["features"]:
        iso = f["properties"]["ADM0_A3"]
        if iso in ("ATA", "ATF"):
            continue
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings, shapes = [], []
        for poly in polys:
            ring = np.array(poly[0], dtype=np.float64)
            if ring[:, 0].max() < -168:
                ring[:, 0] += 360
            ring[:, 1] = [merc(v) for v in ring[:, 1]]
            rings.append(ring)
            shapes.append(Polygon(ring).buffer(0))
        bbox = np.array([[r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()] for r in rings])
        area = sum(s.area for s in shapes)
        countries.append(dict(iso=iso, rings=rings, bbox=bbox, shape=unary_union(shapes), area=area))
    countries.sort(key=lambda c: -c["area"])
    return countries


def outline_rings(countries, isos):
    shapes = [c["shape"].buffer(0.25) for c in countries if c["iso"] in isos]
    if not shapes:
        return []
    u = unary_union(shapes).buffer(-0.25)
    geoms = u.geoms if isinstance(u, MultiPolygon) else [u]
    return [np.array(g.exterior.coords) for g in geoms if g.area > 1.0]


# ---------------------------------------------------------------- timeline

def split_subs(text):
    parts = [p for p in re.split(r"[，。？！；、]", text) if p.strip()]
    out = []
    for p in parts:
        while len(p) > 15:
            out.append(p[:13])
            p = p[13:]
        out.append(p)
    return out


def build_timeline(use_tts=True):
    tl = dict(scenes=[], keys={}, outlines=[], subs=[], total=0.0)
    t = 0.0
    voices = []
    for i, sc in enumerate(SCENES):
        if use_tts:
            clip = audio.tts(sc["text"], BUILD / "tts")
            vdur = len(clip) / audio.SR
        else:
            clip, vdur = None, len(sc["text"]) / 4.6
        lead = 0.9 if i == 0 else 0.35
        dur = max(4.0, vdur + lead + 0.75)
        if i == len(SCENES) - 1:
            dur += 2.0
        voices.append((t + lead, clip))
        tl["scenes"].append(dict(sc, start=t, dur=dur, vstart=t + lead, vdur=vdur))

        chunks = split_subs(sc["text"])
        total_chars = sum(len(c) for c in chunks)
        ct = t + lead
        for c in chunks:
            d = vdur * len(c) / total_chars
            tl["subs"].append((ct, ct + d, c))
            ct += d
        t += dur
    tl["total"] = t

    keys = {iso: [(-1e9, f)] for iso, f in INITIAL.items()}
    su = {iso for iso, f in INITIAL.items() if f == "SU"}
    tl["su_events"] = [(-1e9, frozenset(su))]
    for sc in tl["scenes"]:
        for frac, changes in sc.get("changes", []):
            at = sc["start"] + frac * sc["dur"]
            for iso, f in changes.items():
                keys.setdefault(iso, [(-1e9, "NEUTRAL")]).append((at, f))
                if f == "SU":
                    su.add(iso)
                else:
                    su.discard(iso)
            tl["su_events"].append((at + COLOR_FADE, frozenset(su)))
    tl["keys"] = keys
    return tl, voices


def faction_color(tl, iso, T):
    ks = tl["keys"].get(iso)
    if not ks:
        return FACTIONS["NEUTRAL"]
    idx = 0
    for k, (kt, _) in enumerate(ks):
        if kt <= T:
            idx = k
    cur = FACTIONS[ks[idx][1]]
    if idx == 0:
        return cur
    prev = FACTIONS[ks[idx - 1][1]]
    return lerp_color(prev, cur, ease((T - ks[idx][0]) / COLOR_FADE))


def scene_at(tl, T):
    for i, sc in enumerate(tl["scenes"]):
        if T < sc["start"] + sc["dur"]:
            return i, sc
    return len(tl["scenes"]) - 1, tl["scenes"][-1]


def camera(tl, T):
    i, sc = scene_at(tl, T)
    local = T - sc["start"]
    lon, lat, span = sc["cam"]
    target = (lon, merc(lat), math.log(span * (1 - DRIFT * local / sc["dur"])))
    if i == 0:
        return target[0], target[1], math.exp(target[2])
    plon, plat, pspan = tl["scenes"][i - 1]["cam"]
    prev = (plon, merc(plat), math.log(pspan * (1 - DRIFT)))
    k = ease(local / CAM_MOVE)
    return lerp(prev[0], target[0], k), lerp(prev[1], target[1], k), math.exp(lerp(prev[2], target[2], k))


# ---------------------------------------------------------------- drawing

def make_shade():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    m = 1 - 0.55 * np.clip(r - 0.35, 0, 1)
    top = np.clip((y - 80) / 380, 0, 1) * 0.6 + 0.4
    bottom = np.clip((H - 140 - y) / 380, 0, 1) * 0.55 + 0.45
    m = m * np.minimum(top, bottom)
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).convert("RGB")


def text_center(d, xy, s, size, fill, stroke=5, stroke_fill=(0, 0, 0), sym=False):
    d.text(xy, s, font=font(size, sym), fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)


class Frame:
    def __init__(self, cam):
        self.cx, self.cy, span = cam
        self.s = W / span

    def pt(self, lon, merc_y):
        return (W / 2 + (lon - self.cx) * self.s, H / 2 - (merc_y - self.cy) * self.s)

    def ll(self, lon, lat):
        return self.pt(lon, merc(lat))

    def ring(self, r):
        xs = W / 2 + (r[:, 0] - self.cx) * self.s
        ys = H / 2 - (r[:, 1] - self.cy) * self.s
        return list(zip(xs.tolist(), ys.tolist()))

    def visible(self, bbox, pad=40):
        x0, y1 = self.pt(bbox[0], bbox[1])
        x1, y0 = self.pt(bbox[2], bbox[3])
        return x1 > -pad and x0 < W + pad and y1 > -pad and y0 < H + pad


def draw_arrow(d, fr, a, b, color, p):
    (x0, y0), (x1, y1) = fr.ll(*a), fr.ll(*b)
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    if length < 5:
        return
    cx, cy = (x0 + x1) / 2 - dy * 0.22, (y0 + y1) / 2 + dx * 0.22
    n = max(2, int(40 * p))
    pts = []
    for k in range(n + 1):
        t = p * k / n
        pts.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                    (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1))
    hx, hy = pts[-1]
    px, py = pts[-2]
    ang = math.atan2(hy - py, hx - px)
    width = 16
    head = 44
    base = (hx - math.cos(ang) * head * 0.7, hy - math.sin(ang) * head * 0.7)
    body = pts[:-1] + [base]
    d.line(body, fill=(0, 0, 0), width=width + 8, joint="curve")
    d.line(body, fill=color, width=width, joint="curve")
    tri = [(hx + math.cos(ang) * 6, hy + math.sin(ang) * 6),
           (hx - math.cos(ang - 0.5) * head, hy - math.sin(ang - 0.5) * head),
           (hx - math.cos(ang + 0.5) * head, hy - math.sin(ang + 0.5) * head)]
    d.polygon(tri, fill=color, outline=(0, 0, 0), width=4)


def draw_label(d, fr, label, appear):
    name, lon, lat, *rest = label
    kind = rest[0] if rest else "name"
    x, y = fr.ll(lon, lat)
    pop = ease(appear / 0.3)
    scale = 1 + 0.35 * (1 - pop)
    if kind == "big":
        text_center(d, (x, y), name, int(96 * scale), (255, 245, 220), stroke=7)
    elif kind == "warn":
        size = int(46 * scale)
        f = font(size)
        bx = d.textbbox((x, y), name, font=f, anchor="mm")
        d.rounded_rectangle((bx[0] - 18, bx[1] - 12, bx[2] + 18, bx[3] + 12), 10,
                            fill=(200, 20, 30), outline=(255, 255, 255), width=3)
        d.text((x, y), name, font=f, fill=(255, 255, 255), anchor="mm")
    elif kind == "city":
        r = 11 * scale
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255), outline=(0, 0, 0), width=4)
        text_center(d, (x, y - 46), name, int(46 * scale), (255, 255, 255))
    else:
        text_center(d, (x, y), name, int(44 * scale), (255, 255, 255))


def draw_ui(d, tl, i, sc, T):
    local = T - sc["start"]
    text_center(d, (W / 2, 170), TITLE, 104, (255, 214, 0), stroke=9)

    year = sc["year"]
    changed = i == 0 or tl["scenes"][i - 1]["year"] != year
    pop = ease(local / 0.35) if changed else 1.0
    size = int(64 * (1 + 0.3 * (1 - pop)))
    label = f"{year}年"
    f = font(size)
    bx = d.textbbox((W / 2 + 30, 300), label, font=f, anchor="mm")
    d.rounded_rectangle((bx[0] - 90, bx[1] - 16, bx[2] + 30, bx[3] + 16), 14,
                        fill=(178, 18, 28), outline=GOLD, width=4)
    d.text((W / 2 + 30, 300), label, font=f, fill=(255, 255, 255), anchor="mm")
    d.text((bx[0] - 45, 300), "☭", font=font(int(size * 0.9), sym=True), fill=GOLD, anchor="mm")

    lx = 90
    for key, name in LEGEND:
        d.rounded_rectangle((lx, 1372, lx + 40, 1404), 6, fill=FACTIONS[key], outline=(0, 0, 0), width=3)
        d.text((lx + 52, 1388), name, font=font(34), fill=(235, 235, 235), anchor="lm",
               stroke_width=3, stroke_fill=(0, 0, 0))
        lx += 230

    for s0, s1, txt in tl["subs"]:
        if s0 <= T < s1 + 0.15:
            text_center(d, (W / 2, 1560), txt, 64, (255, 255, 255), stroke=6)
            break


class Renderer:
    def __init__(self, tl):
        self.tl = tl
        self.countries = load_countries()
        self.shade = make_shade()
        cache = {}
        self.su_outlines = []
        for at, su in tl["su_events"]:
            if su not in cache:
                cache[su] = outline_rings(self.countries, su)
            self.su_outlines.append((at, cache[su]))

    def frame(self, n):
        tl = self.tl
        T = n / FPS
        i, sc = scene_at(tl, T)
        local = T - sc["start"]
        fr = Frame(camera(tl, T))
        img = Image.new("RGB", (W, H), OCEAN)
        d = ImageDraw.Draw(img)

        for lon in range(-180, 541, 15):
            x, _ = fr.pt(lon, 0)
            if 0 <= x <= W:
                d.line((x, 0, x, H), fill=GRID, width=1)
        for lat in range(-75, 90, 15):
            _, y = fr.ll(0, lat)
            if 0 <= y <= H:
                d.line((0, y, W, y), fill=GRID, width=1)

        flash = set(sc.get("flash", []))
        pulse = 0.0
        if flash and 0.4 < local < 3.0:
            pulse = 0.5 + 0.5 * math.sin((local - 0.4) * math.pi * 2.4 - math.pi / 2)
        for c in self.countries:
            if not any(fr.visible(b) for b in c["bbox"]):
                continue
            col = faction_color(tl, c["iso"], T)
            outline, width = BORDER, 2
            if c["iso"] in flash and pulse:
                col = lerp_color(col, (255, 255, 255), 0.3 * pulse)
                outline, width = lerp_color(BORDER, (255, 255, 255), pulse), 2 + int(3 * pulse)
            for r, b in zip(c["rings"], c["bbox"]):
                if fr.visible(b):
                    xy = fr.ring(r)
                    if len(xy) >= 3:
                        d.polygon(xy, fill=col, outline=outline, width=width)

        rings = self.su_outlines[0][1]
        for at, rs in self.su_outlines:
            if at <= T:
                rings = rs
        for r in rings:
            xy = fr.ring(r)
            d.line(xy + xy[:1], fill=GOLD, width=4, joint="curve")

        for a, b, faction, frac in sc.get("arrows", []):
            start = frac * sc["dur"]
            if local > start:
                draw_arrow(d, fr, a, b, FACTIONS[faction], ease((local - start) / 1.4))

        for k, label in enumerate(sc.get("labels", [])):
            appear = local - (0.6 + 0.3 * k)
            if appear > 0:
                draw_label(d, fr, label, appear)

        img = ImageChops.multiply(img, self.shade)
        draw_ui(ImageDraw.Draw(img), tl, i, sc, T)

        fade = min(1.0, T / 0.8, (tl["total"] - T) / 1.5)
        if fade < 1.0:
            img = Image.blend(Image.new("RGB", (W, H)), img, max(0.0, fade))
        return img


_R = None


def _work(n):
    return _R.frame(n).tobytes()


def main():
    global _R
    ap = argparse.ArgumentParser(description="Render 《假如苏联没有解体》")
    ap.add_argument("--out", default=str(BUILD / "jiaru_sulian_meiyou_jieti.mp4"))
    ap.add_argument("--bgm", help="optional music file to use instead of the synthesized BGM")
    ap.add_argument("--preview", type=float, nargs="*", help="render still PNGs at these seconds and exit")
    ap.add_argument("--no-tts", action="store_true", help="skip narration (estimate timing from text)")
    ap.add_argument("--jobs", type=int, default=mp.cpu_count())
    args = ap.parse_args()
    BUILD.mkdir(exist_ok=True)

    tl, voices = build_timeline(use_tts=not args.no_tts)
    _R = Renderer(tl)
    print(f"total {tl['total']:.1f}s, {len(tl['scenes'])} scenes", file=sys.stderr)

    if args.preview is not None:
        times = args.preview or [sc["start"] + sc["dur"] * 0.6 for sc in tl["scenes"]]
        for t in times:
            p = BUILD / f"preview_{t:06.2f}.png"
            _R.frame(int(t * FPS)).save(p)
            print(p)
        return

    wav = BUILD / "audio.wav"
    ext = audio.load_any(Path(args.bgm), BUILD) if args.bgm else None
    clips = [(s, c) for s, c in voices if c is not None]
    booms = [sc["start"] + 0.05 for sc in tl["scenes"]]
    audio.save_wav(wav, audio.mix(clips, tl["total"], booms, ext))

    frames = int(tl["total"] * FPS)
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", args.out,
    ], stdin=subprocess.PIPE)
    with mp.get_context("fork").Pool(args.jobs) as pool:
        for k, buf in enumerate(pool.imap(_work, range(frames), chunksize=6)):
            ff.stdin.write(buf)
            if k % (FPS * 10) == 0:
                print(f"frame {k}/{frames}", file=sys.stderr)
    ff.stdin.close()
    ff.wait()
    print(args.out)


if __name__ == "__main__":
    main()

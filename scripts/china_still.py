import math, sys
import src.render as R
import importlib
from PIL import Image, ImageChops
R.FILM = "japan"; R.S = importlib.import_module("src.scenes_japan")
R.K = 1; R.Z = R.S.UI_ZOOM; R.UK = R.K * R.Z; R.UW, R.UH = R.W / R.Z, R.H / R.Z
tl = R.Timeline(); rr = R.Renderer(tl)
def still(T, cam, title, sub, out, labels):
    i, sh = tl.shot_at(T)
    v = R.View((cam[0], R.merc(cam[1]), math.log(cam[2])))
    img = rr.draw_map(T, v, dict(sh, labels=[]), T - sh["start"])
    img = ImageChops.multiply(img, rr.shade)
    ov = R.new("RGBA", (R.W, R.H), k=R.K); d = R.D(ov)
    for lab in labels:
        rr.draw_label(d, v, lab, 1.0)
    R.text(d, (50, 40), title, R.font("serif", 40), R.rgba(R.CREAM, 255))
    d.text((52, 96), sub, font=R.font("sans", 17), fill=R.rgba(R.GRAY, 255))
    img = img.convert("RGBA"); img.alpha_composite(ov); img.convert("RGB").save(out); print(out)
L = [("外蒙古", 103.5, 46.5), ("台湾", 121.0, 23.7, "city"), ("澎湖", 119.0, 23.2, "bldg"), ("钓鱼岛", 123.48, 25.75, "city"),
     ("藏南", 92.6, 27.9, "city"), ("阿克赛钦", 79.5, 35.2, "city"), ("香港", 115.2, 22.7, "bldg"), ("澳门", 112.6, 21.8, "bldg"),
     ("关东州", 121.6, 38.9, "city"), ("海南岛", 109.8, 19.2, "city"), ("西沙群岛", 112.3, 16.5, "city"), ("南沙群岛", 114.4, 10.0, "city"),
     ("东沙", 116.7, 20.7, "city"), ("黄岩岛", 117.75, 15.15, "city"), ("唐努乌梁海（苏联）", 94.4, 51.2, "warn")]
still(14.0, (105, 31, 104), "1945年8月 · 中国", "斜线 = 日军占领区（主权属中国）", "build/china_1945.png", L)
still(178.0, (105, 31, 104), "1946年3月 · 中国", "外蒙古按1946.01.05国民政府承认其独立处理（待定）", "build/china_1946.png", L)

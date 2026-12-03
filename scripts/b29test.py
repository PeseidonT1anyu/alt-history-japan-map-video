import src.render as R, importlib, math
from PIL import Image
R.FILM="japan"; R.S=importlib.import_module("src.scenes_japan")
R.K=1; R.Z=R.S.UI_ZOOM; R.UK=R.Z; R.UW,R.UH=R.W/R.Z,R.H/R.Z
rr=R.Renderer(R.Timeline())
img=Image.new("RGBA",(500,300),(60,70,60,255)); d=R.D(img, R.K)
rr.draw_b29_flight(d,(-400,450),(900,-250),3.0)
img.resize((1000,600)).save("build/b29.png")

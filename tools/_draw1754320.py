# -*- coding: utf-8 -*-
"""用 PIL 重绘 1754320 几何图"""
import os, shutil, math
from PIL import Image, ImageDraw, ImageFont
src = r"E:\jin\netclass\data\media\735723\p735723_044.png"
bak = r"E:\jin\netclass\data\export\_p735723_044_orig.png"
if os.path.exists(src) and not os.path.exists(bak):
    shutil.copy2(src, bak); print("原图备份 ->", bak)

AB, BC, AC = 5.0, 6.0, 4.0
B = (0.0, 0.0); C = (BC, 0.0)
xA = (AB*AB + BC*BC - AC*AC) / (2*BC); yA = math.sqrt(AB*AB - xA*xA)
A = (xA, yA)
D = ((A[0]+B[0])/2, (A[1]+B[1])/2)
E = ((B[0]+C[0])/2, (B[1]+C[1])/2)
F = ((A[0]+C[0])/2, (A[1]+C[1])/2)
print("A(%.3f,%.3f) D(%.3f,%.3f) E(%.3f,%.3f) F(%.3f,%.3f)" % (A+D+E+F))

S = 80  # px per unit
X0, Y0 = -0.55, -0.55   # 左下角数学坐标
WU, HU = 7.2, 4.5
W, H = int(WU*S), int(HU*S)
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
def P(p): return ((p[0]-X0)*S, H - (p[1]-Y0)*S)
for p, q in ((A,B), (B,C), (C,A), (D,F), (F,E)):
    d.line([P(p), P(q)], fill=(0,0,0), width=3)
fp = r"C:\Windows\Fonts\timesi.ttf"
if not os.path.exists(fp): fp = r"C:\Windows\Fonts\georgiai.ttf"
f = ImageFont.truetype(fp, 38)
def L(t, p, dx=0, dy=0, anchor="mm"):
    d.text((P(p)[0]+dx, P(p)[1]+dy), t, font=f, fill=(0,0,0), anchor=anchor)
L("A", A, 2, -26); L("B", B, -26, 20); L("C", C, 26, 20)
L("D", D, -30, -16); L("E", E, -2, 26); L("F", F, 30, -16)
img.save(src, dpi=(300,300))
print("新图", img.size, "%.1f KB" % (os.path.getsize(src)/1024.0))

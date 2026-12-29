# -*- coding: utf-8 -*-
import io, os
from PIL import Image, ImageDraw, ImageFont

src = r'E:\jin\netclass\data\media\735140\p735140_001.png'
im = Image.open(src)
W,H = im.size

canvas = Image.new('RGB',(1000,460),'white')
d = ImageDraw.Draw(canvas)
def font(sz):
    for p in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf']:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
f22=font(22); f16=font(16)

d.text((24,18),'#1724363 图太小 —— 214×45 数轴图渲染前后',fill='black',font=f22)
d.line((24,52,976,52),fill=(200,200,200))

# 改前：max-height 0.95em ≈ 14px 高
h1 = 14; w1 = int(W*h1/H)
before = im.resize((w1,h1), Image.LANCZOS)
d.text((24,90),'改前',fill=(180,60,60),font=f16)
d.text((24,112),'max-height:0.95em',fill=(120,120,120),font=f16)
d.text((24,134),'(≈14px 高 / 67px 宽)',fill=(120,120,120),font=f16)
canvas.paste(before,(150,95))
d.rectangle((149,94,150+w1,95+h1),outline=(180,60,60))

# 改后：width:428px
w2 = min(900, W*2); h2 = int(H*w2/W)
after = im.resize((w2,h2), Image.LANCZOS)
d.text((24,220),'改后',fill=(40,120,60),font=f16)
d.text((24,242),'width:428px',fill=(120,120,120),font=f16)
d.text((24,264),'(≈428px 宽 / 90px 高)',fill=(120,120,120),font=f16)
canvas.paste(after,(150,215))
d.rectangle((149,214,150+w2,215+h2),outline=(40,120,60))

d.text((24,400),'判据：figure_hint 且 位图宽≥160 且 高≤80 且 宽高比≥2.0 且 全题图≤3 → 按 2 倍宽显示（封顶 900px）',fill=(80,80,80),font=f16)

out = r'E:\jin\netclass\data\export\1724363_图太小_前后_20261214.png'
canvas.save(out, optimize=True)
print('saved', out, os.path.getsize(out))

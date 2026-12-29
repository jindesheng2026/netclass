# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc',15)
FB=ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc',16)
rows=[
 (u'#1255674  选项 C', u'x1＝0，x²＝﹣2', u'x₁＝0，x₂＝﹣2'),
 (u'#1254487  选项 A', u'x1＞x²', u'x₁＞x₂'),
 (u'#1740890  选项 B', u'm＜x1＜x²＜n', u'm＜x₁＜x₂＜n'),
 (u'#1052811  选项 C', u'x1＜0，x²＜0', u'x₁＜0，x₂＜0'),
 (u'#2158802  题干', u'x1，x²是…x²-2x=0的两根', u'x₁，x₂是…x²-2x=0的两根'),
 (u'#2158802  选项 B', u'x12-2x1=0', u'x₁²-2x₁=0'),
]
W=760; rowh=62; H=60+len(rows)*rowh+40
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
d.text((20,16),u'下标被解析成上标：改前 / 改后',font=FB,fill='#111')
d.line([(20,44),(W-20,44)],fill='#ccc')
y=58
for tag,a,b in rows:
    d.text((20,y),tag,font=F,fill='#555')
    d.rectangle([188,y-2,458,y+26],fill='#fff1f0',outline='#f5c2c0')
    d.text((196,y+2),a,font=F,fill='#b3261e')
    d.text((472,y+2),u'→',font=FB,fill='#666')
    d.rectangle([500,y-2,740,y+26],fill='#f0f8ef',outline='#bfdcc0')
    d.text((508,y+2),b,font=F,fill='#1e6b2e')
    y+=rowh
im.save(r'E:\jin\netclass\data\export\下标修复_前后对照_20261214.png')
print(im.size)

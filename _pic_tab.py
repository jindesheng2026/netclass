# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0,r'E:\jin\netclass')
import app, db
from PIL import Image, ImageDraw, ImageFont

def font(sz):
    for p in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf']:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

TARGETS=[(1777822,'#1777822'),(1262099,'#1262099'),(1778954,'#1778954')]
def cells_of(html):
    m=re.search(r'<table[^>]*>(.*?)</table>', html, re.S)
    if not m: return None
    out=[]
    for tr in re.findall(r'<tr>(.*?)</tr>', m.group(1), re.S):
        row=[]
        for c in re.findall(r'<(th|td)>(.*?)</\1>', tr, re.S):
            t=re.sub(r'<img[^>]*>','▣',c[1]); row.append(t.strip())
        out.append(row)
    return out

f=font(15); fh=font(17); ft=font(20)
canvas=Image.new('RGB',(1600,1500),'white')
d=ImageDraw.Draw(canvas)
d.text((30,20),'表格题渲染修复：竖线文本 → 真表格（#1777822 / #1262099 / #1778954）',fill='black',font=ft)
d.line((30,54,1570,54),fill=(200,200,200))

y=80
with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    for qid,tag in TARGETS:
        rid,st=c.execute("select resource_id,stem from questions where id=?",[qid]).fetchone()
        with app.app.test_request_context('/'):
            out=app.render_q(st,rid)
        cells=cells_of(out)
        d.text((30,y), tag.replace('#','题目 '), fill=(30,90,160), font=fh); y+=26
        d.text((30,y), '修复后（页面上的真实表格）', fill=(40,120,60), font=f)
        y+=22
        if cells:
            cw=[min(210, max(70, 16*max(len(r[i]) if i<len(r) else 0 for r in cells)+16)) for i in range(max(len(r) for r in cells))]
            x=30
            for ri,row in enumerate(cells):
                x=30; hgt=30
                for ci,val in enumerate(row):
                    w=cw[ci] if ci<len(cw) else 80
                    d.rectangle((x,y,x+w,y+hgt),outline=(150,150,150),fill=(240,248,240) if ri==0 else None)
                    d.text((x+6,y+6), val[:14], fill=(20,20,20), font=f)
                    x+=w
                y+=hgt
            y+=8
        d.text((30,y),'修复前（题干里是一整串竖线文本，表格塌成一行）',fill=(180,60,60),font=f); y+=22
        txt=re.sub(r'【IMG:[^】]+】','▣',st).replace('\n',' ⏎ ')
        d.text((30,y), txt[:96], fill=(120,120,120), font=f); y+=20
        d.text((30,y), txt[96:192], fill=(120,120,120), font=f); y+=34
canvas=canvas.crop((0,0,1600,max(200,y+10)))
outp=r'E:\jin\netclass\data\export\表格题_渲染修复_20261214.png'
canvas.save(outp,optimize=True)
print('saved',outp)

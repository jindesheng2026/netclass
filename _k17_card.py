# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"


def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def card(path, title, cols):
    W, pad = 1240, 34
    colw = (W - pad * 2 - 40) // 3
    tmp = Image.new('RGB', (10, 10))
    d = ImageDraw.Draw(tmp)
    hs = []
    for col in cols:
        y = 0
        for kind, txt in col:
            fn = f(20, True) if kind == 'h' else f(19)
            lines = []
            for raw in txt.split('\n'):
                cur = ''
                for ch in raw:
                    if d.textlength(cur + ch, font=fn) > colw - 14:
                        lines.append(cur)
                        cur = ch
                    else:
                        cur += ch
                lines.append(cur)
            y += len(lines) * (26 if kind == 'h' else 24) + (10 if kind == 'h' else 8)
        hs.append(y)
    H = 150 + max(hs) + 40
    img = Image.new('RGB', (W, H), '#ffffff')
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 96], fill='#12386e')
    d.text((pad, 26), title, font=f(34, True), fill='#ffffff')
    x = pad
    for col in cols:
        y = 128
        for kind, txt in col:
            fn = f(20, True) if kind == 'h' else f(19)
            color = '#12386e' if kind == 'h' else '#222222'
            lines = []
            for raw in txt.split('\n'):
                cur = ''
                for ch in raw:
                    if d.textlength(cur + ch, font=fn) > colw - 14:
                        lines.append(cur)
                        cur = ch
                    else:
                        cur += ch
                lines.append(cur)
            for ln in lines:
                d.text((x, y), ln, font=fn, fill=color)
                y += 26 if kind == 'h' else 24
            y += 10 if kind == 'h' else 8
        x += colw + 20
    img.save(path)
    print('saved', path, img.size)


card(r'E:\jin\netclass\data\export\D444_表格拍平_2026-12-15.png',
     u'D444  表格被拍平成一行（小数点还成了黑块）',
     [[('h', u'#1243106 修前/修后'),
       ('t', u'修前（一行流水）：\nx | 3.23 | 3.24 | 3.25 | 3.26\nax²＋bx＋c | －0.06 | … | 0 ● 09\n判断方程…的范围是（）\n\n修后（真表格）：\n  x      3.23 3.24 3.25 3.26\n  ax²＋bx＋c －0.06 －0.02 0.03 0.09\n\n小数点黑块 → 0.09')],
      [('h', u'根因与关键发现'),
       ('t', u'1 表格拍平成单行，\n  行与行之间没有换行\n2 「.」是 Word 内嵌对象，\n  转 png 后成了黑圆点\n\n关键：app.py 本来就会把\n「换行 + 竖线」的行\n画成带边框表格\n→ 只要把行分隔还原就行')],
      [('h', u'处置与验收'),
       ('t', u'判据：题干无换行 + 竖线≥3\n全库 4,616 题（在池 2,799）\n\ndocx 表格回源重建\n  第一轮 936 题（在池 547）\n  第二轮 84 题（在池 35）\n  合计 1,020 题\n\n护栏：合并单元格/会丢图/\n尾格剥不净 → 一律跳过\n\n未修 3,596（PDF 无表格结构）\n池量 664,263 不变\nGolden 10/10 · 基线题数全 N→N')]])

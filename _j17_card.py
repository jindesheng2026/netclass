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


card(r'E:\jin\netclass\data\export\D443_解析错误两题_2026-12-15.png',
     u'D443  题干被切进选项 · 根号被抽成空格',
     [[('h', u'#1742895 题干断在「（」'),
       ('t', u'修前：\n已知…电流I（\n[电路图]\n选项首项=「是电阻R（Ω）…\n则电流I为（ ）」\n\n修后：\n题干完整 + 电路图在下、\n四选项 1A/2A/3A/5A\n\n口径：题干「（+图」收尾\n且首项含结尾提问括号\n全库 4 题，能重建 1 题')],
      [('h', u'#1913600 根号丢了'),
       ('t', u'原卷：化简 √((a+√5)²)+√((a−√5)²)\n入库：化简 a+ 5 + a− 5\n选项：2 5 / −2 5\n\n根号与被开方式在矢量层，\n文本层只剩骨架（PDF 公式层）\n→ 结论：结构不可复原，出池\n\n同族 43 题（在池 28）中\n14 题同样不可复原 → 出池')],
      [('h', u'处置与验收'),
       ('t', u'A 形态：源行重建 1 题\n选项四切 + 答案字母校验\n\nB 形态：选项 2 5→2√5 共 20 题\n题干 √ 一律不批量插\n（x + 2 y 会被误成 x + √2 y，\n20 题题干已全部回退）\n\n池量 664,272 → 664,263\nGolden 10/10\n基线 4,121 卷变，题数全 N→N\n\n回滚：_d443_bak(id,field,old,new,kind)')]])

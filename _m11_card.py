# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont

F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"


def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def card(path, title, cols):
    W, pad = 1240, 34
    colw = (W - pad * 2 - 40) // 3
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    hs = []
    for col in cols:
        y = 0
        for kind, txt in col:
            fn = f(20, True) if kind == 'h' else f(19)
            n = 0
            for raw in txt.split('\n'):
                cur = ''
                for ch in raw:
                    if d.textlength(cur + ch, font=fn) > colw - 14:
                        n += 1
                        cur = ch
                    else:
                        cur += ch
                n += 1
            y += n * (26 if kind == 'h' else 24) + (10 if kind == 'h' else 8)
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


card(r'E:\jin\netclass\data\export\D446_过程被切到解析_2026-12-15.png',
     u'D446  「小X的解答过程如下」——5 步错解跑进了解析里',
     [[('h', u'#1680999 修前 → 修后'),
       ('t', u'修前（题干只有一句）：\n小汪解答“解分式方程 [图]”\n的过程如下，请指出他解答\n过程中错误步骤的序号，并\n写出正确的解答过程\n\n修后（补回 6 段）：\n解：去分母得 …①\n去括号得 …②\n移项得 …③\n合并同类项得 …④\n系数化为1得 …⑤\n∴ …是原分式方程的解')],
      [('h', u'根因与判据'),
       ('t', u'原卷把「题干 + 错解 5 步」\n写成连续段落，抽取时\n只取第一段 → 5 步落到\n解析尾部，与正确解法\n并存成两条\n\n判据：\n题干含「错误步骤」且\n题干里无 ①②，\n解析里既有 ① 又有 ⑤\n\n全库：含「错误步骤」54\n命中 28，逐条核对后\n真正属本形态只有 2 条')],
      [('h', u'处置与验收'),
       ('t', u'回源段落重建：\n定位题干段，向后收到\n第⑤步后再收一段结论\n图片名 r_NNN 换 p卷号_NNN\n\n解析裁尾：\n按「\\n解：」切段，末段\n同时含 ①⑤ 就删掉\n557 字 → 324 字\n\n其余 26 条不动：\n过程本是一张图 /\nPDF 双栏抽烂 /\n整卷解析错位\n\n池量 664,282 不变\nGolden 10/10\n基线 5,484 卷变化 N→N')]])


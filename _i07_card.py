# -*- coding: utf-8 -*-
"""D441 / D442 交付卡"""
from PIL import Image, ImageDraw, ImageFont

F = r"C:\Windows\Fonts\msyh.ttc"
FB = r"C:\Windows\Fonts\msyhbd.ttc"


def f(sz, bold=False):
    return ImageFont.truetype(FB if bold else F, sz)


def card(path, title, left, mid, right):
    W = 1240
    pad = 34
    H = 0
    cols = [left, mid, right]
    colw = (W - pad * 2 - 40) // 3
    # 估算高度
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
    bodyH = max(hs)
    H = 150 + bodyH + 40
    img = Image.new('RGB', (W, H), '#ffffff')
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 96], fill='#12386e')
    d.text((pad, 26), title, font=f(34, True), fill='#ffffff')
    x = pad
    for col, hh in zip(cols, hs):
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


card(r'E:\jin\netclass\data\export\D441_垂直符号被抽成脱字符_2026-12-15.png',
     u'D441  ⊥ 被抽成 ^（单卷 cmap 坏了）',
     [('h', u'报题 #1919616'),
      ('t', u'修前：已知 e O 为△ABC 的外接圆…\n作 OD ^ AB,OE ^ AC\n\n修后：已知 ⊙O 为△ABC 的外接圆…\n作 OD⊥AB,OE⊥AC\n\n解析里 Q / \\ 独占一行：\n∴ AD = BD，AE = CE\n∵DE 为△ABC 的中位线')],
     [('h', u'根因：不是渲染层'),
      ('t', u'回源同一 PDF：\n1,297 行里 ⊥ 出现 0 次、\n^ 出现 41 次\n\n原文就是 eO / VABC / OD ^ AB\n\n同一 cmap 坏掉：\n⊥→^  ⊙→e  △→V\n∠→Ð  ∵→\\  ∴→Q\n\n正常指数写法是 ^2 / ^(...)\n与「字母 ^ 字母」天然可分')],
     [('h', u'处置与验收'),
      ('t', u'⊥ 还原：3,554 题 / 10,279 处\n同源符号：5,168 题 / 17,881 处\n其中 Q\\n\\ 合并：1,858 题\n\n复扫「字母 ^ 字母」剩 0\n残留行首 \\ 0、eO 0\n四项误伤检查全部 0\n\n池量 664,272 不变\nGolden 10/10\n基线 4,041 卷变，题数全 N→N\n\n回滚：_d441_bak / _d441_b2_bak')])

card(r'E:\jin\netclass\data\export\D442_填空答案填进空位_2026-12-15.png',
     u'D442  填空答案被填进空位（挖空还原）',
     [('h', u'问题形态'),
      ('t', u'原卷：则∠GMN＝＿＿°\n入库：则∠GMN＝ 72 °\n\n答案直接印在题干空位上，\n学生一眼就看到答案。\n\n修后：#13669\n则∠3 ＝ 　 度．\n#133461 电阻R= 　 Ω．\n#212184 则山高MN＝ 　 m．')],
     [('h', u'只看字段必误伤'),
      ('t', u'「答案值出现在题干」\n全库 8,116 条命中，\n绝大多数是给定条件：\n若AB=5，BD=13，则…\n答案 3 命中 FG=3\n\n改判据：副本互证\n同题另一份副本该位置是空的\n→ 证明这里本来是空位')],
     [('h', u'处置与验收'),
      ('t', u'fill 题 130,639\n候选 1,131\n互证通过并挖空 176 题\n（在池 150）\n\n挖空 = 值替换成全角空格\n等号与单位原样保留\n\n池量 664,272 不变\nGolden 10/10\n基线 4,114 卷变，题数全 N→N\n\n回滚：_d442_bak 写回 stem_old\n未互证的 955 条不动')])

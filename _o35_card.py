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
    d.rectangle([0, 0, W, 96], fill='#7b2d26')
    d.text((pad, 26), title, font=f(33, True), fill='#ffffff')
    x = pad
    for col in cols:
        y = 128
        for kind, txt in col:
            fn = f(20, True) if kind == 'h' else f(19)
            color = '#7b2d26' if kind == 'h' else '#222222'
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


card(r'E:\jin\netclass\data\export\D448_填空位残留答案_2026-12-16.png',
     u'D448  「题目有答案」——报题本身已干净，同类还有 122 条',
     [[('h', u'报题 #1721028 核对'),
       ('t', u'题干现在是\n「则∠CAF＝　°．」，空位在\n题干图只画了正五边形、\n外接圆、切线 AF，\n没有辅助线、没有 72\n\n答案 72 只出现在\n「答案与解析」折叠块里\n\nD445 的备份表\n（_d445_b2_bak）记着：\n12-15 已把\n「＝ 72 °」挖成「＝　°」\n\n如果你页面上还看到 72，\n是浏览器停在了旧页面，\n刷新一次即可')],
      [('h', u'同类还有 122 条'),
       ('t', u'都是这种写法：\n「…若∠DEF＝72°，\n则∠GMN＝ 72 °．」\n「…若∠AOB＝72°，\n则∠D＝ 36 度．」\n\n判据三条同时成立：\n① 答案落在行尾\n② 等号前 30 字有则/那么/求\n③ 数字就是 answer\n\n必须排除的：\n其中 x＝1（赋值条件）\n解方程 …＝0（方程本体）\n名师详解/分析：行（解析段）\n（1）… 行（题号）')],
      [('h', u'处置与结果'),
       ('t', u'把「＝ 值」换成「＝　」，\n单位、句号、行尾图标记\n原样保留\n\n首轮 108 条 + 复扫补 14 条\n= 122 条\n\n备份表 _o26_bak 122 行，\n可一条 SQL 回滚\n\n复扫剩 8 条，全部是\n别的形态：口算答案行、\n解析段混入、示例行\n48×16＝768、公式拆行、\n方程本体——没有硬修\n\n池量 664,282 不变\n质检对这 122 条无新增标记')]])

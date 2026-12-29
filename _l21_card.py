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


card(r'E:\jin\netclass\data\export\D445_答案填回题干_2026-12-15.png',
     u'D445  答案写进题干空位 · 判断题符号 · 尾行残行',
     [[('h', u'报题三例（修前 → 修后）'),
       ('t', u'#1721028\n则∠CAF＝ 72 °．\n… \\n15．72\n→ 则∠CAF＝　°．\n\n#1773964\n线段PB的长度是 2x+1 ．\n→ 线段PB的长度是　\n\n#1268517\n∠AGF的度数为 78 °．\n→ ∠AGF的度数为　°．')],
      [('h', u'四种同族形态'),
       ('t', u'A 尾行「题号．答案」 12\nB 判断题 √ × 正确 211\nC 填空答案填空位 1,090\nD answer 装解析段 2,945\n\n判据三层：\n① 答案两侧都有空格\n② 值后只剩单位/句号/括号\n  说明，剥掉后不能为空\n③ 值≥2字，或 1 字 + 单位\n\n题干改动 1,332 题次\nanswer 清洗 2,945 题\n涉及不重复题 4,171')],
      [('h', u'踩坑与验收'),
       ('t', u'坑1 正则 \\s*\\n 自己吃掉\n   换行 → 带图的题全漏\n坑2 允许「后面什么都不剩」\n   → 2,044 条误伤：\n   把「值为 0」「选项 C.」\n   「= −0.6」都挖了\n坑3 替换时句号被一起吃掉\n坑4 连「二、选一选，填一填」\n   题组标题都被挖\n\n池量 664,263 → 664,282\nGolden 10/10\n基线 5,482 卷变化，题数全 N→N')]])


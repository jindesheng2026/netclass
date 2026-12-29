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


card(r'E:\jin\netclass\data\export\D450_误挂答案解析块图_2026-12-16.png',
     u'D450  选项/解析误挂答案解析块图（#1895507）',
     [[('h', u'报题 #1895507 核对'),
       ('t', u'九年级数学·选择题·答案 B\n柳州一模测纸杯直径题\n\n修前：\nD 项 6cm 下挂答案文本块截图\n（2045×432，含答案/分析/详解）\n解析「故选 B」后又挂整页详解\n截图 + 下一题题干残文\n\n回源第 46 页核对：\nA 4.8 / B 5 / C 5.2 / D 6cm\n全部纯文字无图，灰色块是解析区\n答案 B 与解析 5cm 一致')],
      [('h', u'全库同类扫描'),
       ('t', u'选项挂图 choice 38,216 道\n宽长条 11,853（多为合法公式条）\n近方大图 6,891（混合法几何图）\n\n解析带图含「故选」30,894 道\n大块图 62,508\n近方整页 3,261（混合法几何大图）\n\n题干如图扁宽合成图候选 5,248\n\n判据不可靠：尺寸/彩色/墨迹/\n纵向列向段数都分不开一行公式条\n与黑白示意图，不整批删图')],
      [('h', u'处置与遗留'),
       ('t', u'① 摘除误配图 1 条\nD 项去答案块图留 6cm\n解析截到「故选：B．」\nimages 只留题干图\n备份 _q05_bak 3 行可回滚\n\n② 图小遗留：\n题干 966×276 扁宽图被压 1.65em\n判据重叠未敢放宽，候选留痕\n待边框/插画/OCR 判据再分档\n\n验收：全库 1,148,277 不变\n池 663,693、选项坏 892 不变\n指纹/基线卷/真值题不变\ngolden 19 条失败均不含本题')]])

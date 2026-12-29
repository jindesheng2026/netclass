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


card(r'E:\jin\netclass\data\export\D449_选项D残文串入_2026-12-16.png',
     u'D449  选项 D 串入其他选项残文（#2184979）',
     [[('h', u'报题 #2184979 核对'),
       ('t', u'九年级数学·选择题·答案 C\n乒乓球拍阴影面积题\n\n修前 A/B/C 只剩 128π，\n根号项、分式分母、系数\n全堆进 D：\nD = 128π +16 3 +32 3\n +16 3 +32 3 6 3 3 6\n\n回源页图核对四列双行版式，\n重建为 128π/6+16根号3、\n128π/3+32根号3、\n128π/3+16根号3、\n128π/6+32根号3\n\n答案 C 与解析结果一致')],
      [('h', u'全库同类扫描'),
       ('t', u'choice 在池 249,991 道\n判据：第 4 项长度 > 前三项\n均值 1.8 倍；D 内加减号 ≥3\n或数字 token 重复；\n前三项数字主体有交集\n\n分五桶：\n公式残文互串 594\n吞下一题长题干 19,616（另族）\n联立方程选项 240\n长代数式 172\n其余杂态 571\n\n594 再分：\n前三项完整 452\n前三项本身残缺 142\n\n踩坑：见数字就切会误伤，\n边界只认括号簇符号')],
      [('h', u'处置与结果'),
       ('t', u'① 回源重建 1 条：#2184979\n\n② 截尾保留 5 条\nD 主体是完整干扰项，\n残文只在括号簇之后，\n截掉残尾；解析「故选」\n后残文一并清\n\n③ 标坏不进组卷 589 条\n前三项主体残缺、截后仍带\n孤立数字堆/坏符号，文本层\n无法自动复原 → opts_bad=1，\n留库待回源重建\n\n池量 664,282 → 663,693\n选项坏 303 → 892\n指纹/基线卷/真值题不变\n备份 _p07_bak 1,188 行可回滚')]])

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


card(r'E:\jin\netclass\data\export\D447_图太大_2026-12-16.png',
     u'D447  「图太大」——公式图落进插图档，一个式子顶掉半屏',
     [[('h', u'#1696682 修前 → 修后'),
       ('t', u'修前：第 (3) 问里的\nsin∠CMN＝3/5 被撑成\n700×270px，占掉小半屏，\n整题从一屏撑成两屏\n\n修后：回到行内高度\n（3.2em＝48px），\n整题一屏看完\n\n同族一起修好：\n#1258189 抛物线 34 张公式图\nC(0,3)、根号6PD 全部行内\n#1777652 的 OC\n从 300px 大字回到 1.6em\n#1777692 的 AB＝2根号3 同')],
      [('h', u'根因：档位链漏了一档'),
       ('t', u'这张图：位图 2400×992、\n宽高比 0.41、\nwmf 外框只有 99×41pt\n\nD252 要图不超过 3 张\n且题干不含“如图” → 跳过\nD258 要宽高比至少 2.5\n→ 跳过\nD254 公式档只看宽度 2000\n以内 → 跳过\nD253 整页档要高 1350\n以上 → 跳过\n宽扁档要宽高比 0.30\n以内 → 跳过\n块状档只认 700~1200 宽\n→ 跳过\n\n最后落进插图档\nmin(18em,280px)')],
      [('h', u'处置与验收'),
       ('t', u'新增 D447 一档：\n位图宽至少 2000、高至少 300\n宽高比 0.30~0.75\n外框不超过 60pt\n逐张判成 MathType 公式\n即按外框 pt 换算行内高度\n\n踩坑四轮：\n门槛 30 → 20 → 去掉下限\n卷级判 → 逐张读 wmf 记录\n线条不超过 3 → 不超过 6\n（根号是画出来的线条，\nAB＝2根号3 因此漏网）\n\n影响面 2,597 图 / 1,670 题：\n缩小 2,275 张\n280px → 21~48px\n放大 294 张 33 → 40~48px\n最小 21px 仍大于正文 15px\n\n池量 664,282 不变\n引擎指纹 21d5c47a622d 不变\n基线 34,699 卷全 N→N\n回滚：D447=0 重启')]])

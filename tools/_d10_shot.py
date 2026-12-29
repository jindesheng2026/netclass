# -*- coding: utf-8 -*-
"""三分类分布图"""
import os, csv, collections, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
rows = list(csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig')))
tot = sum(int(r['实际题数']) for r in rows)
agg = collections.OrderedDict()
for r in rows:
    c = r['分类']
    a = agg.setdefault(c, [0, 0])
    a[0] += 1; a[1] += int(r['实际题数'])
COL = {'学生版': '#8f98a8', '教师版(带解析)': '#2b5cff', '教师版(纯答案)': '#5b8def',
       '混合': '#e8a33d', '答案册': '#28a745'}
names = ['学生版', '混合', '教师版(带解析)', '教师版(纯答案)', '答案册']
h = ['<html><meta charset="utf-8"><style>',
     'body{font:14px/1.6 "Microsoft YaHei";margin:0;padding:26px;width:900px;background:#f7f8fa}',
     'h1{font-size:20px;margin:0 0 4px} .s{color:#888;font-size:12px;margin-bottom:20px}',
     '.box{background:#fff;border:1px solid #e6e8ec;border-radius:12px;padding:18px 20px;margin-bottom:16px}',
     '.bar{display:flex;align-items:center;margin-bottom:12px}',
     '.nm{width:132px;font-weight:600} .tr{flex:1;background:#f0f2f6;border-radius:6px;height:26px;position:relative}',
     '.fi{height:26px;border-radius:6px} .num{width:190px;text-align:right;font-size:12px;color:#555}',
     '</style><h1>卷三分类判定结果</h1>',
     '<p class="s">49,416 卷 / 1,052,555 题，全库有题的卷；判据只看内容（答案率/解析率/短题干率），不看卷名</p>',
     '<div class="box"><div style="font-weight:700;margin-bottom:14px">按题量（占全库题数）</div>']
for c in names:
    q = agg.get(c, [0, 0])
    pc = q[1] / tot * 100
    h.append('<div class="bar"><div class="nm">%s</div><div class="tr"><div class="fi" style="width:%.1f%%;background:%s"></div></div>'
             '<div class="num">%s 卷 · %s 题 · %.1f%%</div></div>' % (c, max(pc, 0.2), COL[c], format(q[0], ','), format(q[1], ','), pc))
h.append('</div>')
h.append('<div class="box"><div style="font-weight:700;margin-bottom:14px">卷名与内容矛盾 8,434 卷（17.1%）</div>')
sub = [('名为学生版/原卷版，实际内含答案或解析', 4842, '#e35'),
       ('名为含答案/解析版，实际答案率<30%', 3592, '#e8a33d')]
mx = max(x[1] for x in sub)
for lbl, n, col in sub:
    h.append('<div class="bar"><div class="nm" style="width:270px;font-size:12px;font-weight:500">%s</div>'
             '<div class="tr"><div class="fi" style="width:%.1f%%;background:%s"></div></div>'
             '<div class="num">%s 卷</div></div>' % (lbl, n / mx * 100, col, format(n, ',')))
h.append('<div style="font-size:12px;color:#c0392b;margin-top:6px">前者若按卷名投放，会把答案连题干一起发给学生；后者对"含答案"售卖承诺不符。</div></div></body></html>')
hp = os.path.join(OUT, 'd10_tri.html')
open(hp, 'w', encoding='utf-8').write('\n'.join(h))


async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 940, 'height': 700}, device_scale_factor=1.6)
        await pg.goto('file:///E:/jin/netclass/data/export/d10_tri.html')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, 'd10_tri.png'), full_page=True)
        print('页高', await pg.evaluate('document.body.scrollHeight'))
        await br.close()

asyncio.run(shoot())

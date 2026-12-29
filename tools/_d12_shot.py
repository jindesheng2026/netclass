# -*- coding: utf-8 -*-
"""同源卷体检结果图"""
import os, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
layers = [('同版本对（解析打脸对照）', 17094, '#2b5cff'), ('跨版本对（学生↔教师，答案互助）', 2636, '#e8a33d')]
diffs = [('A 侧丢题', 43921, '#8f98a8'), ('B 侧丢题', 40788, '#8f98a8'),
         ('答案有无不一致', 21614, '#e8a33d'), ('题干长度差 >30%', 863, '#d9534f'),
         ('选项项数跨 4 项', 556, '#d9534f')]
h = ['<html><meta charset="utf-8"><style>',
     'body{font:14px/1.65 "Microsoft YaHei";margin:0;padding:26px;width:880px;background:#f7f8fa}',
     'h1{font-size:19px;margin:0 0 4px}.s{color:#888;font-size:12px;margin-bottom:16px}',
     '.kpi{display:flex;gap:12px;margin-bottom:14px}',
     '.k{flex:1;background:#fff;border:1px solid #e6e8ec;border-radius:12px;padding:14px 16px}',
     '.kv{font-size:27px;font-weight:700;line-height:1.1}.kl{font-size:12px;color:#888;margin-top:4px}',
     '.box{background:#fff;border:1px solid #e6e8ec;border-radius:12px;padding:16px 18px;margin-bottom:12px}',
     '.t{font-weight:700;margin-bottom:11px;font-size:13px}',
     '.bar{display:flex;align-items:center;margin-bottom:8px;font-size:13px}',
     '.nm{width:200px}.tr{flex:1;background:#f0f2f6;border-radius:5px;height:20px}',
     '.fi{height:20px;border-radius:5px}.n{width:86px;text-align:right;color:#666;font-size:12px}',
     '.note{font-size:12px;color:#666;background:#fffbe6;border-left:3px solid #e8a33d;padding:8px 12px;border-radius:0 8px 8px 0}',
     '</style><h1>同源卷交叉校验（全库免费体检）</h1>',
     '<p class="s">同一份原卷在库里收两次，两套解析就是彼此的标准答案——不用翻原卷就能定位切错</p>',
     '<div class="kpi">']
for v, l, c in (('19,730', '同源卷对', '#2b5cff'), ('21,711 卷', '涉及卷（占全库 43.9%）', '#2b5cff'),
                ('2,200 题', '可免费回填答案（84 卷）', '#e8a33d')):
    h.append('<div class="k"><div class="kv" style="color:%s">%s</div><div class="kl">%s</div></div>' % (c, v, l))
h.append('</div><div class="box"><div class="t">同源对分层</div>')
mx = max(x[1] for x in layers)
for nm, v, c in layers:
    h.append('<div class="bar"><div class="nm">%s</div><div class="tr"><div class="fi" style="width:%.1f%%;background:%s"></div></div><div class="n">%d 对</div></div>'
             % (nm, v / mx * 100, c, v))
h.append('</div><div class="box"><div class="t">同版本对的解析差异（27,740 对次）</div>')
mx2 = max(x[1] for x in diffs)
for nm, v, c in diffs:
    h.append('<div class="bar"><div class="nm">%s</div><div class="tr"><div class="fi" style="width:%.1f%%;background:%s"></div></div><div class="n">%d 条</div></div>'
             % (nm, v / mx2 * 100, c, v))
h.append('</div><div class="note">丢题两列量最大，说明"同一原卷切出不同题数"是主要病；但红色两口（题干长度差、选项跨 4 项）量小、指向最准——一处 4 选项一处 3 选项，就是选项塌缩；一处题干长一处短，就是截断。</div></body></html>')
hp = os.path.join(OUT, 'd12_src.html')
open(hp, 'w', encoding='utf-8').write('\n'.join(h))


async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 920, 'height': 700}, device_scale_factor=1.6)
        await pg.goto('file:///E:/jin/netclass/data/export/d12_src.html')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, 'd12_src.png'), full_page=True)
        print('页高', await pg.evaluate('document.body.scrollHeight'))
        await br.close()

asyncio.run(shoot())

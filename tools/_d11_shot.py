# -*- coding: utf-8 -*-
"""结构三分类器评估图"""
import os, asyncio
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
d600 = {'学生版': 227, '教师版': 328, '答案册': 31, '不确定': 14}
d79 = {'学生版': 27, '教师版': 35, '答案册': 13, '不确定': 4}
mat = [('学生版', 195, 32), ('教师版', 67, 261), ('答案册', 24, 7), ('不确定', 14, 0)]
COL = {'学生版': '#8f98a8', '教师版': '#2b5cff', '答案册': '#e8a33d', '不确定': '#c9ced8'}
h = ['<html><meta charset="utf-8"><style>',
     'body{font:14px/1.6 "Microsoft YaHei";margin:0;padding:26px;width:880px;background:#f7f8fa}',
     'h1{font-size:19px;margin:0 0 4px}.s{color:#888;font-size:12px;margin-bottom:18px}',
     '.box{background:#fff;border:1px solid #e6e8ec;border-radius:12px;padding:16px 18px;margin-bottom:14px}',
     '.t{font-weight:700;margin-bottom:12px;font-size:13px}',
     '.bar{display:flex;align-items:center;margin-bottom:9px;font-size:13px}',
     '.nm{width:92px}.tr{flex:1;background:#f0f2f6;border-radius:5px;height:22px}',
     '.fi{height:22px;border-radius:5px}.n{width:76px;text-align:right;color:#666;font-size:12px}',
     'table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #e6e8ec;padding:8px 14px;text-align:center}',
     'th{background:#f5f6fa;color:#444;font-weight:600}.hl{background:#fff8e8}',
     '</style><h1>卷三分类器（结构口径）</h1>',
     '<p class="s">判据只看文档结构：答案标记是否紧跟每题、是否集中在文末、题号与选项密度</p>']
for lbl, d, tot in (('600 卷训练集', d600, 600), ('79 卷问题批次', d79, 79)):
    h.append('<div class="box"><div class="t">%s（%d 卷）</div>' % (lbl, tot))
    mx = max(d.values())
    for k in ('学生版', '教师版', '答案册', '不确定'):
        h.append('<div class="bar"><div class="nm">%s</div><div class="tr"><div class="fi" style="width:%.1f%%;background:%s"></div></div>'
                 '<div class="n">%d 卷</div></div>' % (k, d[k] / mx * 100, COL[k], d[k]))
    h.append('</div>')
h.append('<div class="box"><div class="t">与库内口径（整卷有无答案）对照 · 600 卷</div>')
h.append('<table><tr><th>结构分类</th><th>库内=学生版</th><th>库内=教师版</th><th>说明</th></tr>')
note = {'学生版': '题区无答案', '教师版': '答案紧跟每题', '答案册': '答案集中文末', '不确定': '标记稀疏'}
for k, a, b in mat:
    h.append('<tr%s><td class="hl"><b>%s</b></td><td>%d</td><td>%d</td><td style="color:#888;font-size:12px">%s</td></tr>'
             % (' style="background:#fafbfd"' if a < b else '', k, a, b, note[k]))
h.append('</table><div style="font-size:12px;color:#888;margin-top:8px">两列不一致是口径不同：库内只问"整卷有没有答案"，结构问"答案在哪"——切分要的是后者。</div></div></body></html>')
hp = os.path.join(OUT, 'd11_clf.html')
open(hp, 'w', encoding='utf-8').write('\n'.join(h))


async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 920, 'height': 720}, device_scale_factor=1.6)
        await pg.goto('file:///E:/jin/netclass/data/export/d11_clf.html')
        await pg.wait_for_timeout(400)
        await pg.screenshot(path=os.path.join(OUT, 'd11_clf.png'), full_page=True)
        print('页高', await pg.evaluate('document.body.scrollHeight'))
        await br.close()

asyncio.run(shoot())

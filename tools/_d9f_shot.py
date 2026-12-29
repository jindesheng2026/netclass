# -*- coding: utf-8 -*-
"""刷新前后对比图：3 题 before/after 文本 + 页面态"""
import os, re, json, sqlite3, asyncio, html
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'export')
QIDS = [87440, 86120, 13584, 86503]
bak = {}
for f in ('D9F_all_20261210_123450.json', 'D9F2_20261210_123751.json'):
    for b in json.load(open(os.path.join(BASE, 'data', 'backup', f), encoding='utf-8')):
        if b['id'] in QIDS:
            bak[b['id']] = b
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
rows = {r[0]: r for r in con.execute('SELECT id,stem,options,analysis FROM questions WHERE id IN (%s)' % ','.join(map(str, QIDS)))}
con.close()


def pick(txt, n=180):
    t = (txt or '').replace('\n', ' ')
    return t[:n] + ('…' if len(t) > n else '')


def diff_part(before, after):
    i = 0
    while i < min(len(before), len(after)) and before[i] == after[i]:
        i += 1
    s = max(0, i - 60)
    return before[s:i + 90].replace('\n', ' '), after[s:i + 90].replace('\n', ' ')


cards = []
for qid in QIDS:
    b = bak.get(qid)
    r = rows.get(qid)
    if not b or not r:
        continue
    for f, label in (('stem', '题干'), ('options', '选项'), ('analysis', '解析')):
        old, new = b.get(f) or '', r[{'stem': 1, 'options': 2, 'analysis': 3}[f]] or ''
        if old == new:
            continue
        o, n = diff_part(old, new)
        cards.append((qid, label, o, n))
print(len(cards), '处差异')
h = ['<html><meta charset="utf-8"><style>',
     'body{font:14px/1.7 "Microsoft YaHei";background:#f7f8fa;margin:0;padding:26px;width:980px}',
     'h1{font-size:19px;margin:0 0 6px}p.sub{color:#888;font-size:12px;margin:0 0 18px}',
     '.c{background:#fff;border:1px solid #e6e8ec;border-radius:10px;padding:14px 16px;margin-bottom:14px}',
     '.t{font-weight:700;color:#2b5cff;margin-bottom:8px}',
     '.row{display:flex;gap:10px}.b{flex:1;background:#fff5f5;border-left:3px solid #e35;padding:8px 10px;border-radius:5px}',
     '.a{flex:1;background:#f2fbf5;border-left:3px solid #28a745;padding:8px 10px;border-radius:5px}',
     'b{color:#c0392b}.g{color:#1e7e34}.lbl{font-size:11px;color:#999;display:block;margin-bottom:3px}',
     '</style><h1>裸指数 → 上标：库内刷新前后</h1>',
     '<p class="sub">左侧红=刷新前（库里存的拍平文本）／右侧绿=刷新后（补回 Unicode 上标），2026-12-10 全库执行</p>']
for qid, label, o, n in cards:
    h.append('<div class="c"><div class="t">#%d · %s</div><div class="row">' % (qid, label))
    h.append('<div class="b"><span class="lbl">刷新前</span>%s</div>' % html.escape(o))
    h.append('<div class="a"><span class="lbl">刷新后</span>%s</div></div></div>' % html.escape(n))
hp = os.path.join(OUT, 'd9f_diff.html')
open(hp, 'w', encoding='utf-8').write('\n'.join(h))


async def shoot():
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        br = await p.chromium.launch()
        pg = await br.new_page(viewport={'width': 1020, 'height': 800}, device_scale_factor=1.6)
        await pg.goto('file:///E:/jin/netclass/data/export/d9f_diff.html')
        await pg.wait_for_timeout(500)
        hh = await pg.evaluate('document.body.scrollHeight')
        await pg.screenshot(path=os.path.join(OUT, 'd9f_diff.png'), full_page=True)
        print('页高', hh)
        await br.close()

asyncio.run(shoot())

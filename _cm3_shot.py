# -*- coding: utf-8 -*-
u"""CM3 补题效果对照图：3 卷 × 3 题，渲染题干/选项/答案"""
import sys, sqlite3, re, asyncio
sys.path.insert(0, r'E:\jin\netclass')
import app
app.app.config['SERVER_NAME'] = '127.0.0.1:8000'

RIDS = [(53642, u'初一计算800题答案（纯答案册）'),
        (737034, u'九上期末压轴题 38 考点'),
        (741444, u'10.5 用二元一次方程组解决问题（分层练习）')]


def fix(h):
    return re.sub(r'src="/media/', 'src="file:///E:/jin/netclass/data/media/', h)


c = sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.row_factory = sqlite3.Row
html = ''
with app.app.test_request_context('/'):
    for rid, label in RIDS:
        r = c.execute('SELECT name,question_count,answer_count FROM resources WHERE id=?', (rid,)).fetchone()
        added = c.execute('SELECT count(*),sum(has_answer) FROM _cm3_add_bak_20261212 WHERE resource_id=?', (rid,)).fetchone()
        html += (u'<div class="head"><span class="rid">卷 %d</span> %s<br>'
                 u'<span class="meta">库内 %d 题 / %d 有答案　·　本轮补进 %d 题（%d 带答案）</span></div>' % (
                     rid, r['name'][:58], r['question_count'] or 0, r['answer_count'] or 0, added[0], added[1] or 0))
        qs = c.execute("""SELECT q.seq,q.stem,q.options,q.answer,substr(q.analysis,1,90) an FROM questions q
            WHERE q.resource_id=? AND q.id IN (SELECT id FROM _cm3_add_bak_20261212 WHERE resource_id=?) AND q.has_answer=1
            ORDER BY q.seq LIMIT 3""", (rid, rid)).fetchall()
        if not qs:
            qs = c.execute("""SELECT q.seq,q.stem,q.options,q.answer,substr(q.analysis,1,90) an FROM questions q
                WHERE q.resource_id=? AND q.id IN (SELECT id FROM _cm3_add_bak_20261212 WHERE resource_id=?)
                ORDER BY q.seq LIMIT 3""", (rid, rid)).fetchall()
        for q in qs:
            ans = q['answer'] or u'—'
            body = fix(app.render_q(q['stem'], rid))
            if q['options']:
                try:
                    import json
                    for i, o in enumerate(json.loads(q['options'])):
                        body += u'<div class="opt">%s．%s</div>' % ('ABCDE'[i] if i < 5 else '?', fix(app.render_q(o, rid)))
                except Exception:
                    pass
            html += (u'<div class="q"><div class="sq">第 %s 题</div>%s'
                     u'<div class="ans">答案 <b>%s</b></div></div>' % (q['seq'], body, ans))

doc = u"""<!doctype html><meta charset="utf-8"><style>
body{margin:0;padding:20px;background:#f4f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222}
h2{margin:0 0 4px;font-size:18px;color:#1a56c4}
.sub{color:#8a94a6;font-size:12px;margin-bottom:14px}
.head{background:#eef3fb;border-left:4px solid #1a56c4;border-radius:6px;padding:9px 13px;margin:16px 0 8px;line-height:1.7}
.rid{background:#1a56c4;color:#fff;font-size:11px;border-radius:3px;padding:1px 6px;margin-right:6px}
.meta{color:#5b6b82;font-size:12px}
.q{background:#fff;border-radius:8px;padding:10px 14px;margin-bottom:8px;box-shadow:0 1px 3px rgba(0,0,0,.07);line-height:1.95}
.sq{font-size:12px;color:#8a94a6;margin-bottom:2px}
.opt{margin-left:14px;color:#33415c}
.ans{margin-top:6px;font-size:13px;color:#2a7a4b}
img.q-img{vertical-align:middle;max-width:100%%}
</style><h2>2026-12-12 · 初中数学 A 类卷补题效果</h2>
<div class="sub">下面每题都是本轮从原卷重新解析出来、之前库里根本没有的题，答案同样来自原卷。</div>%s""" % html
p = r'E:\jin\netclass\data\export\_cm3_effect.html'
open(p, 'w', encoding='utf-8').write(doc)


async def shot(hp, out):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={'width': 880, 'height': 1000}, device_scale_factor=1)
        await pg.goto('file:///' + hp.replace('\\', '/'))
        await pg.wait_for_timeout(1200)
        await pg.screenshot(path=out, full_page=True)
        await b.close()
    return out

print(asyncio.run(shot(p, r'E:\jin\netclass\data\export\CM3_补题效果_20261212.png')))

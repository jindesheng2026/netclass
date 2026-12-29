# -*- coding: utf-8 -*-
"""§156 15 题 before/after 两页截图"""
import sys, os, json
sys.path.insert(0, r'E:\jin\netclass')
import app, db
from markupsafe import Markup
from playwright.sync_api import sync_playwright

OUT = r'E:\jin\netclass\data\export'
IDS = [1289639, 1947828, 1280969, 1960343, 1953040, 1947569, 1943345,
       2257977, 1949044, 1286138, 1948501, 2144907, 2110183, 1875654, 1876816]
BAK = '_q15_bak'

DOC = u"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
body{margin:0;padding:20px 24px;background:#f4f5f7;font-family:"Microsoft YaHei",sans-serif;font-size:13px;color:#222}
.wrap{width:880px}
h1{font-size:16px;margin:0 0 12px}
.card{background:#fff;border-radius:8px;padding:12px 14px;margin:0 0 12px;box-shadow:0 1px 3px rgba(0,0,0,.09)}
.hd{font-size:12px;color:#666;margin:0 0 8px;border-bottom:1px solid #eee;padding-bottom:5px}
.lbl{display:inline-block;font-size:11px;padding:1px 6px;border-radius:4px;margin-right:6px}
.b{background:#fdeaea;color:#b42318}
.a{background:#e8f5ec;color:#0f7b35}
.row{display:flex;gap:12px}
.col{flex:1;min-width:0}
.q{line-height:1.65;word-break:break-word}
.ops{color:#333;font-size:12px}
.meta{font-size:11px;color:#888;margin-top:5px}
.tag{font-size:11px;color:#0f7b35}
</style></head><body><div class="wrap">__BODY__</div></body></html>"""

def brief(rid, d, tag):
    h = [Markup(u'<div class="col"><span class="lbl %s">%s</span>' % (tag, u'修复前' if tag == 'b' else u'修复后'))]
    st = d.get('stem') or ''
    try:
        sh = Markup(str(app.render_q(st, rid, opt=False)))
    except Exception:
        sh = Markup((st or '').replace('<', '&lt;'))
    if len(st) > 260:
        sh = Markup(str(sh)[:1200] + u' …')
    h.append(Markup(u'<div class="q">') + sh + Markup(u'</div>'))
    ops = d.get('options') or '[]'
    if ops and ops != '[]':
        try:
            o = json.loads(ops)
            h.append(Markup(u'<div class="ops">' + u'｜'.join(u'%s．%s' % ('ABCDEFG'[i], x[:60]) for i, x in enumerate(o)) + u'</div>'))
        except Exception:
            pass
    h.append(Markup(u'<div class="meta">答案：%s</div>' % (d.get('answer') or u'（空）')[:60].replace('<', '&lt;')))
    h.append(Markup(u'<div class="meta">解析：%s</div>' % (d.get('analysis') or u'（空）').replace('\n', ' ')[:110].replace('<', '&lt;')))
    h.append(Markup(u'<div class="meta">pickable=%s</div>' % d.get('pickable')))
    h.append(Markup(u'</div>'))
    return u''.join(str(x) for x in h)

def card(qid):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        r = c.execute('select id,resource_id,seq,stem,options,answer,analysis,images,pickable from questions where id=?', (qid,)).fetchone()
        bk = c.execute('select * from %s where id=?' % BAK, (qid,)).fetchone()
        bc = [d[0] for d in c.execute('select * from %s limit 0' % BAK).description]
    if not r:
        return u''
    now = {'resource_id': r[1], 'stem': r[3], 'options': r[4], 'answer': r[5], 'analysis': r[6], 'pickable': r[8]}
    before = dict(zip(bc, bk)) if bk else None
    rid = now['resource_id']
    h = [Markup(u'<div class="card"><div class="hd">#%d　seq%s　卷 %s' % (qid, r[2], rid))]
    if now['pickable'] == 0:
        h.append(Markup(u'　<span class="tag">→ 出池</span>'))
    h.append(Markup(u'</div><div class="row">'))
    h.append(Markup(brief(rid, before, 'b') if before else u'<div class="col">（无备份）</div>'))
    h.append(Markup(brief(rid, now, 'a')))
    h.append(Markup(u'</div></div>'))
    return u''.join(str(x) for x in h)

def shots(part_ids, h1, fn):
    body = u'<h1>%s</h1>' % h1 + u''.join(card(i) for i in part_ids)
    hp = os.path.join(OUT, '_q15_preview_%s.html' % fn.split('_')[-1].replace('.png', ''))
    open(hp, 'w', encoding='utf-8').write(DOC.replace('__BODY__', body))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': 928, 'height': 1200}, device_scale_factor=2)
        pg.goto('file:///' + hp.replace('\\', '/'))
        pg.wait_for_timeout(1000)
        out = os.path.join(OUT, fn)
        pg.screenshot(path=out, full_page=True)
        b.close()
    import PIL.Image as I
    print('→', out, I.open(out).size)

shots(IDS[:8], u'§156 解析错误 15 题（第三批）—— 1/2（前 8 题）', '解析错误15题_修复前后_1_20261214.png')
shots(IDS[8:], u'§156 解析错误 15 题（第三批）—— 2/2（后 7 题）', '解析错误15题_修复前后_2_20261214.png')

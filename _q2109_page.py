# -*- coding: utf-8 -*-
"""§163 前后对照页 + 截图"""
import sys
sys.path.insert(0, r'E:\jin\netclass')
import db, app

CSS = '''
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
'''

DOC = '''<!doctype html><meta charset="utf-8">
<style>
body{background:#f4f5f7;margin:0;padding:22px;font-family:-apple-system,"Microsoft YaHei",sans-serif;font-size:15px;color:#1f2329}
.wrap{max-width:900px;margin:0 auto}
.card{background:#fff;border-radius:10px;padding:16px 18px;margin-bottom:18px;box-shadow:0 1px 3px rgba(0,0,0,.07)}
.hd{font-size:13px;color:#5b6572;margin-bottom:12px;padding-bottom:8px;border-bottom:1px solid #eceef1}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:2px 8px;border-radius:4px;margin:14px 0 8px}
.before{background:#fdecec;color:#c0392b}
.after{background:#e8f7ee;color:#1a7f45}
.box{border-left:3px solid #ddd;padding:8px 12px;margin-bottom:6px;line-height:1.85}
.boxb{border-color:#eab6b6;background:#fffafa}
.boxa{border-color:#8fd3a8;background:#fafffc}
.ans{color:#c0392b;font-size:14px}
.ana{color:#4a5560;font-size:13.5px;border-top:1px dashed #e3e6ea;margin-top:10px;padding-top:9px;line-height:1.9}
.cta{font-size:12px;color:#9aa3ae;margin-top:8px}
</style>
<div class="wrap">__BODY__</div>
<style>''' + CSS + '''</style>
'''.replace('__BODY__', '__BODY__')


def card(qid, rid, bef, aft, extra=''):
    with app.app.test_request_context('/'):
        bs = str(app.render_q(bef.get('stem') or '', rid))
        ba = str(app.render_q(bef.get('answer') or '', rid))
        bna = str(app.render_q((bef.get('analysis') or '')[:400], rid))
        a_s = str(app.render_q(aft.get('stem') or '', rid))
        a_a = str(app.render_q(aft.get('answer') or '', rid))
        a_na = str(app.render_q((aft.get('analysis') or '')[:400], rid))
    def fx(x):
        return x.replace('src="/media/', 'src="file:///E:/jin/netclass/data/media/')
    return ('<div class="card"><div class="hd">KOD</div>'
            '<div class="tag before">修复前</div>'
            '<div class="box boxb">' + fx(bs) + '</div>'
            '<div class="box boxb"><div class="ans">答案：' + fx(ba) + '</div></div>'
            '<div class="box boxb"><div class="ana">' + (fx(bna) or '<span style="color:#bbb">（空）</span>') + '</div></div>'
            '<div class="tag after">修复后</div>'
            '<div class="box boxa">' + fx(a_s) + '</div>'
            '<div class="box boxa"><div class="ans">答案：' + fx(a_a) + '</div></div>'
            '<div class="box boxa"><div class="ana">' + (fx(a_na) or '<span style="color:#bbb">（空）</span>') + '</div></div>'
            + extra + '</div>').replace('KOD', '#%s' % qid)


with db.db() as c:
    c.execute('PRAGMA busy_timeout=900000')
    body = ''
    for qid in (2109740, 2145111):
        b = c.execute('select resource_id,stem,answer,analysis from _q2109_bak where id=?', (qid,)).fetchone()
        a = c.execute('select resource_id,stem,answer,analysis from questions where id=?', (qid,)).fetchone()
        bt = tuple(b); at = tuple(a)
        rid = bt[0]
        bef = {'stem': bt[1], 'answer': bt[2], 'analysis': bt[3]}
        aft = {'stem': at[1], 'answer': at[2], 'analysis': at[3]}
        note = u'<div class="cta">题干尾部「2022-2023 学年…期末数学试卷」已删｜answer 由整段题干改为真答案｜解析删掉重复断头与版权声明</div>' if qid == 2109740 else u'<div class="cta">上标全丢：2x÷2y → 2^(x)÷2^(y)，2^(x−y)、2^(2)、a^(m)÷a^(n) 全部补回</div>'
        body += card(qid, rid, bef, aft, note)

html = DOC.replace('__BODY__', body)
p = r'E:\jin\netclass\data\export\_q2109_preview.html'
open(p, 'w', encoding='utf-8').write(html)
print('页 →', p)

# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
import db, app

PAIRS = [(2084357,2147843), (2147194,2114407), (2145091,1648137)]

def card(qid, src_table, tagcls, tag):
    sql = "select qtype,stem,options,answer,analysis,resource_id,pickable from questions where id=?"
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        r = c.execute(sql, (qid,)).fetchone()
        if r is None and src_table:
            r = c.execute("select qtype,stem,options,answer,analysis,resource_id,pickable from %s where id=? and rowid=(select min(rowid) from %s where id=?)" % (src_table, src_table), (qid,)).fetchone()
        t = tuple(r)
    rid = t[5]
    try:
        ol = json.loads(t[2] or "[]")
    except Exception:
        ol = []
    with app.app.test_request_context("/"):
        stem = app.render_q(t[1] or "", rid)
        anl = app.render_q(t[4] or "", rid) if t[4] else ""
        ans = app.render_q(t[3] or "", rid)
        oh = [app.render_q(o, rid, opt=True) for o in ol]
    h = u'<div class="h">%s · #%s <span style="color:#999;font-size:.78em">%s</span></div>' % (tag, qid, t[0])
    b = [h, u'<div class="lab">题干</div><div class="txt">%s</div>' % stem]
    if oh:
        letters = "ABCD"
        b.append(u'<div class="lab">选项</div><div class="opts">' +
                 u"".join(u'<div class="opt"><b>%s</b>．%s</div>' % (letters[i] if i < 4 else "?", oh[i]) for i in range(len(oh))) + u'</div>')
    b.append(u'<div class="lab">答案</div><div class="txt ans">%s</div>' % (ans or u"（空）"))
    b.append(u'<div class="lab">解析</div><div class="txt">%s</div>' % anl if anl else u'<div class="lab">解析</div><div class="txt dim">（空）</div>')
    return u'<div class="card %s">%s</div>' % (tagcls, "".join(b))

DOC = u"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:24px 30px;font:15px/1.9 "Microsoft YaHei","PingFang SC",sans-serif;color:#222;background:#fff}
.card{border:1px solid #e2e2e2;border-radius:9px;padding:14px 16px 16px;margin:0 0 16px;background:#fff}
.card.before{background:#fdf7f7;border-color:#eccfcf}
.card.after{background:#f6fbf6;border-color:#c6e5c6}
.h{font-size:12.5px;color:#777;margin:0 0 8px;font-weight:600}
.lab{display:inline-block;font-size:11px;color:#999;border-left:3px solid #ccc;padding-left:6px;margin:12px 0 3px}
.txt{white-space:pre-wrap;line-height:2}
.opts{line-height:2.1}
.opt{display:inline-block;min-width:46%;padding-right:14px}
.ans{color:#b3261e;font-weight:600}
.dim{color:#999}
img{max-width:100%;height:auto;vertical-align:middle;margin:2px 0}
.mfrac{display:inline-flex;flex-direction:column;vertical-align:0.48em;text-align:center;margin:0 0.1em;line-height:1.04;font-size:0.7em}
.mnum{border-bottom:1px solid currentColor;padding:0 0.2em}
.mden{padding:0 0.2em}
.mrad{display:inline-flex;align-items:baseline;line-height:1}
.msym{font-size:1.02em;margin-right:-0.02em}
.mradic{border-top:1.3px solid currentColor;padding:0 0.12em 0 0.05em;display:inline-block}
sup{font-size:.72em;vertical-align:.55em;line-height:0}
</style></head><body>__BODY__</body></html>"""

html = []
for pair in PAIRS:
    for qid in pair:
        html.append(card(qid, "_q6err5_bak", "before", u"修复前"))
        html.append(card(qid, None, "after", u"修复后"))
p = r"E:\jin\netclass\data\export\_q6e3_cmp.html"
open(p, "w", encoding="utf-8").write(DOC.replace("__BODY__", "\n".join(html)))
print("页 →", p)

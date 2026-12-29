# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, r"E:\jin\netclass")
import db, app

QIDS = [2084357, 2147843, 2147194, 2114407, 2145091, 1648137]
TAG = {2114407: u"已出池（缺陷题）"}

def build(qid):
    with db.db() as c:
        c.execute("PRAGMA busy_timeout=900000")
        r = c.execute("select q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.resource_id,q.pickable from questions q where q.id=?", (qid,)).fetchone()
        t = tuple(r)
    rid = t[6]
    try:
        ol = json.loads(t[2] or "[]")
    except Exception:
        ol = []
    with app.app.test_request_context("/"):
        stem = app.render_q(t[1] or "", rid)
        anl = app.render_q(t[4] or "", rid) if t[4] else ""
        ans = app.render_q(t[3] or "", rid)
        oh = [app.render_q(o, rid, opt=True) for o in ol]
    opthtml = u"".join(u'<div class="opt"><b>%s</b>．%s</div>' % ("ABCD"[:1][0], "") for _ in [0])
    parts = []
    if oh:
        letters = "ABCD"
        parts.append(u'<div class="lab">选项</div><div class="opts">' +
                     u"".join(u'<div class="opt"><b>%s</b>．%s</div>' % (letters[i] if i < 4 else "?", oh[i]) for i in range(len(oh))) + u'</div>')
    head = u'<div class="h">#%s <span style="color:#888;font-size:.78em">%s</span>%s</div>' % (
        qid, t[0], (u' <span style="color:#c00;font-size:.78em;font-weight:600">%s</span>' % TAG[qid]) if qid in TAG else u"")
    body = [head,
            u'<div class="lab">题干</div><div class="txt">%s</div>' % stem]
    body += parts
    body.append(u'<div class="lab">答案</div><div class="txt ans">%s</div>' % (ans or u"（空）"))
    body.append(u'<div class="lab">解析</div><div class="txt">%s</div>' % anl if anl else u'<div class="lab">解析</div><div class="txt dim">（空）</div>')
    return u'<div class="card">%s</div>' % "".join(body)

DOC = u"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
body{margin:0;padding:26px 32px;font:15px/1.9 "Microsoft YaHei","PingFang SC",sans-serif;color:#222;background:#fff}
.card{border:1px solid #c6e5c6;border-radius:9px;padding:15px 18px 17px;margin:0 0 18px;background:#f6fbf6}
.h{font-size:13px;color:#777;margin:0 0 8px;font-weight:600}
.lab{display:inline-block;font-size:11px;color:#999;border-left:3px solid #ccc;padding-left:6px;margin:14px 0 3px}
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
p = r"E:\jin\netclass\data\export\_q6e3_preview.html"
open(p, "w", encoding="utf-8").write(DOC.replace("__BODY__", "\n".join(build(q) for q in QIDS)))
print("页 →", p)

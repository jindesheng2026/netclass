# -*- coding: utf-8 -*-
import sys, os, re, base64, html
sys.path.insert(0, r'E:\jin\netclass')
import app, db

MEDIA = r'E:\jin\netclass\data\media'
OUT = r'E:\jin\netclass\data\export\_qchart_preview2.html'

CASES = [
    (2138581, '用户报 · 湘教版6.2统计图第3题'),
    (1843501, '用户报 · 冀教第1章有理数第18题'),
    (235072, '批量样本 · 六年级体育成绩统计表'),
    (1607560, '批量样本 · 石灰石碳酸钙测定'),
]


def inline(h):
    def rep(m):
        p = m.group(1)
        rel = p.replace('/media/', '').replace('/', os.sep)
        fp = os.path.join(MEDIA, rel)
        if not os.path.isfile(fp):
            return m.group(0)
        with open(fp, 'rb') as f:
            b = base64.b64encode(f.read()).decode()
        ext = os.path.splitext(fp)[1].lower().lstrip('.')
        ext = 'jpeg' if ext in ('jpg', 'jpeg') else ext
        return 'src="data:image/%s;base64,%s"' % (ext, b)
    return re.sub(r'src="(/media/[^"]+)"', rep, h)


blk = []
with app.app.test_request_context('/'):
    with db.db() as c:
        c.execute('PRAGMA busy_timeout=900000')
        for qid, tag in CASES:
            r = c.execute('select id,resource_id,stem,answer from questions where id=?', (qid,)).fetchone()
            b = c.execute('select stem from _qchart_bak where id=?', (qid,)).fetchone()
            if not b:
                b = c.execute('select stem from _q2chart_bak where id=?', (qid,)).fetchone()
            old = b[0] if b else u'（无备份）'
            new = r[2]
            ho = inline(app.render_q(old, r[1], opt=False)) if b else u'<div class="none">—</div>'
            hn = inline(app.render_q(new, r[1], opt=False))
            blk.append(u'''
<div class="case">
  <div class="hdr">#{0} <span class="tag">{1}</span> <span class="ans">答案：{2}</span></div>
  <div class="cols">
    <div class="col"><div class="lab bad">修复前</div><div class="body">{3}</div></div>
    <div class="col"><div class="lab good">修复后</div><div class="body">{4}</div></div>
  </div>
</div>''' .format(qid, html.escape(tag), html.escape((r[3] or '')[:40]), ho, hn))

HTML = u'''<!doctype html><html><head><meta charset="utf-8">
<style>
body{{margin:0;padding:18px;background:#f5f6f8;font-family:"Microsoft YaHei",sans-serif;font-size:15px;color:#222;width:1360px}}
h1{{font-size:20px;margin:0 0 14px}}
.case{{background:#fff;border:1px solid #dcdfe4;border-radius:8px;margin-bottom:16px;overflow:hidden}}
.hdr{{padding:9px 14px;background:#f0f2f5;border-bottom:1px solid #e3e6ea;font-weight:600;font-size:15px}}
.tag{{font-weight:400;color:#888;font-size:13px;margin-left:6px}}
.ans{{float:right;font-weight:400;color:#2a7;font-size:13px}}
.cols{{display:flex}}
.col{{flex:1;padding:12px 16px;border-right:1px dashed #e0e3e7;min-width:0}}
.col:last-child{{border-right:none}}
.lab{{font-size:12px;font-weight:700;margin-bottom:8px;display:inline-block;padding:2px 8px;border-radius:3px}}
.bad{{background:#ffecec;color:#c33}}
.good{{background:#e9f7ef;color:#18794e}}
.body{{line-height:1.75;word-break:break-word}}
table.q-table{{border-collapse:collapse;margin:8px 0}}
table.q-table td,table.q-table th{{border:1px solid #999;padding:4px 10px;font-size:14px}}
table.q-table th{{background:#f2f4f7;font-weight:600}}
img{{max-width:100%}}
.none{{color:#aaa}}
</style></head><body><h1>表格拍平 → 真表格（2 题用户报 + 2 题批量抽样）</h1>{0}</body></html>'''

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(HTML.format(''.join(blk)))
print('已写', OUT, os.path.getsize(OUT))

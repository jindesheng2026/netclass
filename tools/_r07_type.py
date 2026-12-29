# -*- coding: utf-8 -*-
"""R07 二级分型：原卷 PDF 文本层里，题干后面 A–D 是「有字」还是「空标签/图片」。
有字 = 解析器漏抓文字选项 -> 整卷重解析；空标签 = 选项本来是图 -> 出池最稳。"""
import os, sys, re, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_kit
from issue_scan import FILTERS, DB

try:
    import pymupdf
except Exception:
    import fitz as pymupdf

LBL = re.compile(u'(?<![A-Za-z0-9])[ABCD][．.、:：]\\s*([^\\s]{0,})')
def _norm(s):
    return re.sub(u'[\\s\\u3000]', '', s or '')

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

out = []
for i, q in enumerate(hits, 1):
    pdf = review_kit.to_pdf(q['resource_id'])
    loc = review_kit.locate(q)
    pg = (loc['pages'] or [1])[0]
    txt = ''
    if pdf:
        d = pymupdf.open(pdf)
        if 0 < pg <= d.page_count:
            txt = d[pg - 1].get_text()
        d.close()
    nt = _norm(txt)
    head = _norm(q.get('stem'))[:24]
    pos = nt.find(head) if head else -1
    seg = nt[pos:pos + 600] if pos >= 0 else ''
    labs = {}
    for m in LBL.finditer(seg):
        if m.group(1) == 'ABCD':  # 形如 A．B．C．D 空标签串
            continue
        ch = m.group(0)[0]
        if ch in labs:
            continue
        labs[ch] = m.group(1)[:12]
    filled = [k for k, v in labs.items() if len(v) >= 2]
    kind = '文字选项(漏抓)' if len(filled) >= 3 else ('空标签(图选项)' if labs else '题干后无A-D标签')
    out.append((i, q['id'], kind, len(filled), '/'.join('%s=%s' % (k, labs[k]) for k in sorted(labs))[:120]))
    print('%2d #%s %-14s 有字%d  %s' % (i, q['id'], kind, len(filled), out[-1][4]))

kinds = {}
for r in out:
    kinds[r[2]] = kinds.get(r[2], 0) + 1
print('\n分型汇总：', kinds)

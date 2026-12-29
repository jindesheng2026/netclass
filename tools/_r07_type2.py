# -*- coding: utf-8 -*-
"""R07 二级分型的准版：在 PDF 文本层里，把题干后的 A．/B．/C．/D．各自截到下一个标签，
看每段是否有实质文字（>=2 个字符）。>=3 段有字 = 文字选项被漏抓；否则 = 选项本来是图。
输出 CSV：data\\export\\R07_分型_20261211.csv"""
import os, sys, re, csv, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_kit
from issue_scan import FILTERS, DB
try:
    import pymupdf
except Exception:
    import fitz as pymupdf

LBL = re.compile(u'(?<![A-Za-z0-9])[ABCD][．.、:：]')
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
    heads = (loc['pages'] or [])
    txt = ''
    if pdf:
        d = pymupdf.open(pdf)
        for p in heads:
            if 0 < p <= d.page_count:
                txt += '\n' + d[p - 1].get_text()
        d.close()
    nt = _norm(txt)
    stem = _norm(q.get('stem'))
    pos = -1
    for L in (30, 20, 12, 8):
        k = stem[:L]
        if len(k) >= 6:
            pos = nt.find(k)
            if pos >= 0:
                break
    seg = nt[pos:pos + 700] if pos >= 0 else ''
    ms = list(LBL.finditer(seg))
    parts = {}
    for j, m in enumerate(ms):
        ch = m.group(0)[0]
        if ch in parts:
            continue
        end = ms[j + 1].start() if j + 1 < len(ms) else len(seg)
        body = seg[m.end():end]
        parts[ch] = body[:40]
    filled = [k for k in 'ABCD' if len(re.sub(u'[．.、]', '', parts.get(k, ''))) >= 2]
    if len(filled) >= 3:
        kind = '文字选项(解析器漏抓)'
        act = '整卷重解析补选项'
    elif len(filled) <= 1 and len(parts) >= 2:
        kind = '图选项(卷面A-D是图)'
        act = '出池(留档待整卷补图)'
    else:
        kind = '拿不准'
        act = '人工核原卷'
    out.append({'序号': i, '题目ID': q['id'], '资源ID': q['resource_id'], '页': pg,
                '分型': kind, '建议动作': act, '页上A-D片段': ' | '.join('%s:%s' % (k, parts[k]) for k in 'ABCD' if k in parts)[:160]})
    print('%2d #%-8s %-16s %s   %s' % (i, q['id'], kind, act, out[-1]['页上A-D片段'][:90]))

path = os.path.join(ROOT, 'data', 'export', 'R07_分型_20261211.csv')
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
k = {}
for r in out:
    k[r['分型']] = k.get(r['分型'], 0) + 1
print('\n汇总：', k, '->', path)

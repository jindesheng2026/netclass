# -*- coding: utf-8 -*-
"""汇总 30 卷 OCR 试点结果：CSV + 控制台报告"""
import json, os, sqlite3, statistics

ROOT = r'E:\jin\netclass'
rows = json.load(open(os.path.join(ROOT, 'data', 'export', 'ocr试点', '_summary.json'), encoding='utf-8'))
con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row

# 库内现状
db = {}
for r in con.execute('SELECT id,name,subject,grade,parse_status,question_count,answer_count,text_len FROM resources'):
    db[r['id']] = dict(r)

out = []
for r in rows:
    d = db.get(r['id'], {})
    confs = [q['conf'] for q in r['questions']] or [0]
    low = sum(1 for q in r['questions'] if q['conf'] < 0.80)
    out.append(dict(
        rid=r['id'], name=r['name'],
        db_st=r['db_status'], db_grade=r['db_grade'], db_q=d.get('question_count'),
        db_a=d.get('answer_count'),
        pages=r['ocr_pages'], ocr_q=r['n_stem'], ocr_a=r['n_ans'],
        decl=r['decl_total'], decl_map=r['declared'], gaps=len(r['seq_gaps']), seq_max=r['seq_max'],
        edition=r['edition'], grade=r['grade'],
        med_conf=round(statistics.median(confs), 2), low_conf=low,
        qtypes=';'.join('%s%s' % (k, v) for k, v in r['qtypes'].items()),
        chars=r['char_len'],
    ))

import csv
fn = os.path.join(ROOT, 'data', 'export', 'OCR试点_30卷_结果_20261208.csv')
with open(fn, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print('CSV →', fn)

# 报告
print('\n== 逐卷 ==')
print('%-6s %-6s %5s %5s %5s %6s %5s %-8s %-6s %s' % ('卷', '库状态', 'OCR题', '答案', '声明', '缺号', '中位信', '版本', '年级', '卷名'))
for r in out:
    print('%-6s %-6s %5s %5s %5s %6s %5s %-8s %-6s %s' % (
        r['rid'], r['db_st'], r['ocr_q'], r['ocr_a'], r['decl'] or '-', r['gaps'],
        r['med_conf'], r['edition'] or '-', r['grade'] or '-', (r['name'] or '')[:26]))

ok = [r for r in out if r['ocr_q'] > 0]
print('\n== 汇总 ==')
print('成功出题 %d/%d 卷（0 题 %d 卷）' % (len(ok), len(out), len(out) - len(ok)))
if ok:
    print('题数中位 %.0f，最多 %d，最少 %d' % (
        statistics.median([r['ocr_q'] for r in ok]), max(r['ocr_q'] for r in ok), min(r['ocr_q'] for r in ok)))
    gap0 = [r for r in ok if r['gaps'] == 0]
    print('题号无缺号 %d/%d 卷' % (len(gap0), len(ok)))
decl = [r for r in ok if r['decl']]
print('与卷面声明题数相等 %d/%d 卷（声明已知的）' % (
    sum(1 for r in decl if r['ocr_q'] == r['decl']), len(decl)))
import re as _re


def qtype_counts(s):
    out = {}
    for part in (s or '').split(';'):
        m = _re.match(r'(\D+?)(\d+)$', part)
        if m:
            out[m.group(1)] = int(m.group(2))
    return out


hit = 0
for r in out:
    if not r['decl']:
        continue
    # 声明只覆盖部分段时，跳过缺失段
    qc = qtype_counts(r['qtypes'])
    good = all(abs(qc.get(k, 0) - v) <= 1 for k, v in (r.get('decl_map') or {}).items())
    hit += 1 if good else 0
print('题型分段与卷面声明一致（每段题数误差≤1）%d/%d 卷' % (hit, len([r for r in out if r['decl']])))
print('有答案页 %d/%d 卷' % (sum(1 for r in out if r['ocr_a'] > 0), len(out)))
print('版本识别命中 %d 卷（其余为无版本标注的联考/真题）' % sum(1 for r in out if r['edition']))
gr = [r for r in out if r['grade'] and r['db_grade']]
print('年级识别 %d 卷，其中与库一致 %d 卷' % (
    sum(1 for r in out if r['grade']),
    sum(1 for r in gr if r['grade'] == r['db_grade'])))
lowq = sum(r['low_conf'] for r in out)
totq = sum(r['ocr_q'] for r in out)
print('低置信（<0.80）题 %d/%d' % (lowq, totq))


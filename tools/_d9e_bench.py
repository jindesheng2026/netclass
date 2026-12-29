# -*- coding: utf-8 -*-
"""200 卷重解析试点（dry：只对照，不写库）
用法：python tools/_d9e_bench.py <start> <count>
输出：data/export/D9E_重解析对照_<start>.csv
"""
import os, re, sys, json, sqlite3, shutil, time, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import textkit, parser

START = int(sys.argv[1]) if len(sys.argv) > 1 else 0
COUNT = int(sys.argv[2]) if len(sys.argv) > 2 else 50
IMG = re.compile(r'【IMG:[^】]*】')
SUP1 = re.compile(r'(?<![A-Za-z0-9.])[xynabcmptk]([0-9]{1,3})(?![0-9A-Za-z])')
SUP2 = re.compile(r'(?<![A-Za-z0-9.])[1-9]([0-9])(?=[a-zA-Z])')
ANSHEAD = re.compile(r'(?m)^\s*(解[:：]|答案[:：]?|答[:：]|分析[:：]?|证明[:：]?|点评)')

con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
con.row_factory = sqlite3.Row
cur = con.cursor()

# 固定抽样：按 id 稳定排序取 200 卷（数学、题数>=5、文件存在）
allrids = [r[0] for r in cur.execute(
    "SELECT id FROM resources WHERE subject='数学' AND question_count>=5 AND path IS NOT NULL ORDER BY id")]
step = max(1, len(allrids) // 200)
pick = allrids[::step][:200]
batch = pick[START:START + COUNT]
print('总候选 %d，本批 %d 卷（%d..%d）' % (len(allrids), len(batch), START, START + len(batch)))

def norm(s):
    return re.sub(r'\s+', '', IMG.sub('', s or ''))

def bare_n(opts):
    n = 0
    for o in opts or []:
        t = IMG.sub('', o or '')
        n += len(SUP1.findall(t)) + len(SUP2.findall(t))
    return n

TMP = os.path.join(BASE, 'data', 'export', '_d9e_tmp')
rows_out = []
for rid in batch:
    r = cur.execute("SELECT id,name,path,unit FROM resources WHERE id=?", (rid,)).fetchone()
    if not r or not os.path.exists(r['path']):
        rows_out.append({'rid': rid, 'name': (r['name'] if r else '')[:40], 'verdict': '原文件缺失'})
        continue
    old = cur.execute("SELECT seq,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()
    md = os.path.join(TMP, str(rid))
    shutil.rmtree(md, ignore_errors=True); os.makedirs(md, exist_ok=True)
    t0 = time.time()
    try:
        lines, _ = textkit.extract_text_lines(r['path'], md, 'p%d' % rid)
        qs = parser.parse_lines(lines, unit_hint=r['unit'] or '', subject='数学')
    except Exception as e:
        rows_out.append({'rid': rid, 'name': (r['name'] or '')[:40], 'verdict': '抽取失败:' + str(e)[:40]})
        shutil.rmtree(md, ignore_errors=True)
        continue
    shutil.rmtree(md, ignore_errors=True)

    old_k = collections.Counter(norm(o['stem'])[:20] for o in old)
    new_k = collections.Counter(norm(q.get('stem'))[:20] for q in qs)
    same = sum(min(old_k[k], new_k[k]) for k in old_k)
    only_new = sum(new_k.values()) - same
    only_old = sum(old_k.values()) - same

    old_choice = [json.loads(o['options'] or '[]') for o in old if o['qtype'] in ('choice', 'multi')]
    new_choice = [list(q.get('options') or []) for q in qs if q.get('qtype') in ('choice', 'multi')]
    old_bare = sum(bare_n(o) for o in old_choice)
    new_bare = sum(bare_n(o) for o in new_choice)
    old_ansfake = sum(1 for o in old if ANSHEAD.match(norm(o['stem'])[:40]) or '解:' in (o['stem'] or '')[:30])
    new_ansfake = sum(1 for q in qs if '解:' in (q.get('stem') or '')[:30] or '解：' in (q.get('stem') or '')[:30])
    old_lt4 = sum(1 for o in old_choice if len(o) < 4)
    new_lt4 = sum(1 for o in new_choice if len(o) < 4)

    verdict = '保持'
    if only_new > max(2, len(old) * 0.25) and only_new > only_old * 2:
        verdict = '建议换新'
    elif only_old > 2:
        verdict = '新解析丢题-需人工'
    elif new_bare < old_bare and old_bare - new_bare >= 2:
        verdict = '上标改善-可换新'
    rows_out.append({'rid': rid, 'name': (r['name'] or '')[:40], 'old_n': len(old), 'new_n': len(qs),
                     'same': same, 'only_new': only_new, 'only_old': only_old,
                     'old_bare': old_bare, 'new_bare': new_bare,
                     'old_ansfake': old_ansfake, 'new_ansfake': new_ansfake,
                     'old_lt4': old_lt4, 'new_lt4': new_lt4,
                     'sec': round(time.time() - t0, 1), 'verdict': verdict})

import csv
cs = os.path.join(BASE, 'data', 'export', 'D9E_重解析对照_%03d.csv' % START)
fields = ['rid', 'name', 'old_n', 'new_n', 'same', 'only_new', 'only_old', 'old_bare', 'new_bare',
          'old_ansfake', 'new_ansfake', 'old_lt4', 'new_lt4', 'sec', 'verdict']
with open(cs, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
    w.writeheader(); w.writerows(rows_out)
print('写出', cs, len(rows_out), '行')
print('\n结论分布：', collections.Counter(x.get('verdict') for x in rows_out))
ok = [x for x in rows_out if 'verdict' in x and x.get('old_n') is not None]
if ok:
    print('旧总题 %d / 新总题 %d' % (sum(x['old_n'] for x in ok), sum(x['new_n'] for x in ok)))
    print('裸数字 旧 %d / 新 %d' % (sum(x['old_bare'] for x in ok), sum(x['new_bare'] for x in ok)))
    print('答案段假题 旧 %d / 新 %d' % (sum(x['old_ansfake'] for x in ok), sum(x['new_ansfake'] for x in ok)))
con.close()

# -*- coding: utf-8 -*-
"""刷新效果复核：备份统计 + 全库混用病例重扫"""
import os, re, sys, json, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

# 1) 备份统计
bp = os.path.join(BASE, 'data', 'backup', 'D9F_all_20261210_123450.json')
bak = json.load(open(bp, encoding='utf-8'))
bare = re.compile(r'[A-Za-z][0-9]{1,2}(?![0-9])')
sup = re.compile(r'[\u00b2\u00b3\u2074-\u2079]')
st = collections.Counter()
for b in bak:
    for f in ('stem', 'options', 'analysis'):
        v = b.get(f) or ''
        if sup.search(v) and bare.search(v):
            st[f] += 1
print('备份题数 %d；改动前仍含“裸数字+上标混用”的字段数 %s' % (len(bak), dict(st)))

# 2) 全库重扫（数学选择题）
rows = cur.execute("""SELECT q.id,q.stem,q.options,q.analysis FROM questions q JOIN resources r ON q.resource_id=r.id
 WHERE q.qtype='choice' AND (r.subject LIKE '%数学%' OR r.name LIKE '%数学%')""").fetchall()
print('扫描数学选择题 %d 道' % len(rows))
hit_all = hit_high = 0
sample = []
for qid, stem, opts, ana in rows:
    txt = (stem or '') + (opts or '') + (ana or '')
    s = len(sup.findall(txt)); b = len(bare.findall(txt))
    if s and b:
        hit_all += 1
        # 高置信：同一字段内既有上标又有裸数字，且裸数字紧跟字母
        if sample and len(sample) >= 8:
            continue
        sample.append((qid, s, b))
print('仍含混用（上标+裸数字同题）%d 道（原台账 7,220 道 / 高置信 634）' % hit_all)
print('样例：')
for qid, s, b in sample[:8]:
    print('  #%d 上标%d 裸数字%d' % (qid, s, b))
con.close()

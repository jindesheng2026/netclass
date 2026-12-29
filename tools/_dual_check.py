# -*- coding: utf-8 -*-
"""1,721 卷「学生版+解析版同文件」里，选择题答案不像选项的比例（疑似整卷错位的可用判据）"""
import sqlite3, csv, re, os, collections

ROOT = r'E:\jin\netclass'
CSV = os.path.join(ROOT, 'data', 'export', '学生版解析版同文件_20261208_180415.csv')
rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
rids = [int(r['rid']) for r in rows]
print('同文件卷', len(rids))

con = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'))
con.row_factory = sqlite3.Row
ANS_OK = re.compile(r'^\s*[A-H]{1,4}\s*[．.、,，]?\s*$')
ANS_OK2 = re.compile(r'故选\s*[:：]?\s*[A-H]{1,4}|^[A-H][．.、]')

def verdict(ans):
    a = (ans or '').strip()
    if not a:
        return 'empty'
    if ANS_OK.match(a) or ANS_OK2.search(a[:24]):
        return 'ok'
    return 'odd'

tot = collections.Counter()
by_paper = []
for rid in rids:
    qs = con.execute("SELECT answer FROM questions WHERE resource_id=? AND qtype='choice'", (rid,)).fetchall()
    if not qs:
        continue
    c = collections.Counter(verdict(r['answer']) for r in qs)
    tot.update(c)
    odd_rate = (c['odd'] + c['empty']) / max(1, len(qs))
    by_paper.append((rid, len(qs), c['ok'], c['odd'], c['empty'], round(odd_rate, 3)))

print('选择题答案判定分布', tot)
print('有选择题的卷', len(by_paper))
bad = [x for x in by_paper if x[5] >= 0.6]
print('odd+empty ≥60% 的卷', len(bad))
for x in sorted(bad, key=lambda z: -z[1])[:15]:
    print(x)

# 全库基线（随机 3000 卷对比）
base = collections.Counter()
samp = con.execute("SELECT id FROM resources WHERE question_count>3 ORDER BY RANDOM() LIMIT 3000").fetchall()
for r in samp:
    qs = con.execute("SELECT answer FROM questions WHERE resource_id=? AND qtype='choice'", (r[0],)).fetchall()
    if qs:
        base.update(verdict(q['answer']) for q in qs)
print('全库随机 3000 卷基线', base)

# -*- coding: utf-8 -*-
"""新旧同卷对照：按 path 找同一份文件，比较题数/答案数/抽样题干"""
import csv, sqlite3, os, collections
ROOT = r'E:\jin\netclass'
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db')); c.row_factory = sqlite3.Row
old = list(csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'Q7_删除前_卷名册_20261210.csv'), encoding='utf-8-sig')))
oldmap = {r['path']: r for r in old}
new = {r['path']: dict(r) for r in c.execute("select id,path,name,question_count,answer_count,parse_status,quality from resources where path like ?",
                                              (r'D:\资料库\01 教学资源\初中\七年级\数学%',))}
same = [p for p in oldmap if p in new]
print('同名文件: 旧 %d / 新 %d / 两边都有 %d' % (len(old), len(new), len(same)))
up = down = eq = 0
deltas = []
for p in same:
    o, n = int(oldmap[p]['question_count'] or 0), int(new[p]['question_count'] or 0)
    oa, na = int(oldmap[p]['answer_count'] or 0), int(new[p]['answer_count'] or 0)
    deltas.append((n - o, na - oa, p))
    if n > o: up += 1
    elif n < o: down += 1
    else: eq += 1
print('题数 增 %d / 减 %d / 持平 %d' % (up, down, eq))
print('答案 增 %d / 减 %d / 持平 %d' % (
    sum(1 for d in deltas if d[1] > 0), sum(1 for d in deltas if d[1] < 0), sum(1 for d in deltas if d[1] == 0)))
print('合计新增题 %d，合计减少题 %d，净 %+d' % (
    sum(d[0] for d in deltas if d[0] > 0), sum(-d[0] for d in deltas if d[0] < 0), sum(d[0] for d in deltas)))

print('\n=== 变化最大的 6 卷（题数）===')
def show(path, n_o, a_o):
    rid = new[path]['id']
    print('\n%s\n  旧 %d 题 %d 答 → 新 %d 题 %d 答 [%s]' % (
        os.path.basename(path)[:60], n_o, a_o, new[path]['question_count'], new[path]['answer_count'], new[path]['parse_status']))
    rows = c.execute('select seq,stem,answer,has_answer from questions where resource_id=? order by seq limit 4', (rid,)).fetchall()
    for r in rows:
        print('   #%s %s\n      A=%r' % (r['seq'], (r['stem'] or '')[:60].replace('\n', ' '), (r['answer'] or '')[:36]))
for d in sorted(deltas, key=lambda x: -abs(x[0]))[:3]:
    show(d[2], int(oldmap[d[2]]['question_count'] or 0), int(oldmap[d[2]]['answer_count'] or 0))
print('\n=== 答案从 0 变有的 3 卷 ===')
z = [d for d in deltas if d[1] > 0][:3]
for d in z:
    show(d[2], int(oldmap[d[2]]['question_count'] or 0), int(oldmap[d[2]]['answer_count'] or 0))

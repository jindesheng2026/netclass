# -*- coding: utf-8 -*-
"""用合并后的答案门（parser._ans_sane）给 20 卷库内答案做体检：
   这批卷里有多少条答案形态可疑、分布在哪些卷、原因是什么（只读，不写库）"""
import sys, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

RIDS = [734845, 736336, 737554, 732928, 7458, 53658, 733195, 45523, 25278, 18128,
        732534, 735004, 16062, 56788, 732426, 56718, 27633, 6258, 6259, 6256]
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('rid\tname\t题\t有答案\t判脏\t拒收率')
tot = ok = bad = 0
per = {}
for rid in RIDS:
    r = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    qs = [dict(x) for x in con.execute(
        'SELECT id,qtype,stem,answer,has_answer FROM questions WHERE resource_id=?', (rid,))]
    ans = [q for q in qs if (q['answer'] or '').strip()]
    rej = []
    for q in ans:
        good, why = P._ans_sane(q, q['answer'], why=True)
        if not good:
            rej.append((q, why))
    per[rid] = rej
    tot += len(ans)
    bad += len(rej)
    name = (r['name'] if r else '')[:24]
    print('%s\t%s\t%d\t%d\t%d\t%s' % (rid, name, len(qs), len(ans), len(rej),
          ('%.0f%%' % (100.0 * len(rej) / len(ans))) if ans else '-'))
print('合计 有答案 %d / 判脏 %d = %.1f%%' % (tot, bad, 100.0 * bad / max(1, tot)))
print('\n判脏明细（按卷，最多 6 条/卷）：')
for rid, rej in per.items():
    if not rej:
        continue
    print('  [%s]' % rid)
    for q, why in rej[:6]:
        print('    %-8s %-6s [%s] ans=%r' % (q['id'], q['qtype'], why, (q['answer'] or '')[:36]))

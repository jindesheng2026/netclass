# -*- coding: utf-8 -*-
"""答案卷识别：ans_paper 命中率 ≥80% 的卷 → 卷级答案卷（先统计，不改库）"""
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

print('resources 是否有卷级标记列：',
      [c[1] for c in con.execute('PRAGMA table_info(resources)')
       if c[1] in ('is_answer_key', 'ans_key', 'note', 'memo', 'kind', 'category')])

rows = con.execute("""SELECT q.rid, COUNT(*) n,
                             (SELECT COUNT(*) FROM questions q2 WHERE q2.resource_id=q.rid) tot,
                             r.name, r.parse_status
                      FROM (SELECT DISTINCT rid FROM quality_flags WHERE flag='ans_paper' AND active=1) q
                      LEFT JOIN resources r ON r.id=q.rid
                      GROUP BY q.rid""").fetchall()
print('有 ans_paper 标记的卷：', len(rows))
hi = [x for x in rows if x['tot'] and x['n'] / x['tot'] >= 0.8]
mid = [x for x in rows if x['tot'] and 0.3 <= x['n'] / x['tot'] < 0.8]
low = [x for x in rows if x['tot'] and x['n'] / x['tot'] < 0.3]
print('  ≥80%%（整卷答案卷）：%d 卷' % len(hi))
print('  30–80%%（部分）：%d 卷' % len(mid))
print('  <30%%（个别题）：%d 卷' % len(low))
print('\n≥80% 的前 12 卷:')
for x in hi[:12]:
    print('  %-7d %4.0f%%  %-10s %s' % (x['rid'], 100 * x['n'] / x['tot'], x['parse_status'], (x['name'] or '')[:44]))
print('\n53640 在名单里：', any(x['rid'] == 53640 for x in hi))

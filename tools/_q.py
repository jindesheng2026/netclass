# -*- coding: utf-8 -*-
"""卷体检小工具：python _q.py <rid> [<rid> ...]"""
import sys, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
for rid in [int(x) for x in sys.argv[1:]]:
    n = con.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    rng = con.execute('SELECT MIN(seq),MAX(seq),COUNT(*),SUM(qtype IN ("choice","multi")),SUM(has_answer=1) '
                      'FROM questions WHERE resource_id=?', (rid,)).fetchone()
    print('\n%s %s' % (rid, (n[0] or '')[:56]))
    print('  seq %s..%s 题数 %s 选择题 %s 已有答案 %s' % rng)
    for q in con.execute('SELECT seq,qtype,substr(stem,1,38),answer FROM questions WHERE resource_id=? '
                         'ORDER BY seq LIMIT 4', (rid,)):
        print('   seq%-4s %-7s ans=%-5r %s' % (q[0], q[1], q[3], q[2]))

# -*- coding: utf-8 -*-
"""勘查：seq 与卷面题号的关系、纯公式题在原卷里的位置"""
import sqlite3, os, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import origcheck as oc

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row

for rid in (738872, 738883, 739420):
    r = con.execute("SELECT path,name,subject FROM resources WHERE id=?", (rid,)).fetchone()
    if not r or not r['path'] or not os.path.exists(r['path']):
        print(rid, '无文件', r['path'] if r else None)
        continue
    qs = [dict(x) for x in con.execute(
        "SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,))]
    subsup = any(k in (r['subject'] or '') for k in ('化学', '科学', '物理'))
    pairs, verdict = oc.check_file(r['path'], qs, subsup=subsup)
    print('=== 卷%d %s verdict=%s 题%d' % (rid, (r['name'] or '')[:30], verdict, len(pairs)))
    for seq, n, cov in pairs[:30]:
        print('   seq=%-4s 卷面=%-4s cov=%.2f' % (seq, n, cov))
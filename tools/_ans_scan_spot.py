# -*- coding: utf-8 -*-
"""抽查高危卷：把被判脏的答案按卷列出来，判断是真脏还是判据太紧。"""
import sys, sqlite3, csv, collections
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

RIDS = [44508, 42450, 37773, 728665, 728360, 13389, 731306, 737000, 53642]
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
for rid in RIDS:
    nm = con.execute('SELECT name,subject FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n=== %s %s %s' % (rid, nm['subject'] if nm else '', (nm['name'] if nm else '')[:40]))
    rows = con.execute('SELECT id,seq,qtype,answer FROM questions WHERE resource_id=? '
                       'AND answer IS NOT NULL AND length(answer)>0 ORDER BY seq LIMIT 14', (rid,)).fetchall()
    for r in rows:
        ok, why = P._ans_sane({'stem': '', 'qtype': r['qtype']}, r['answer'], why=True)
        print('  %-8s seq=%-3s %-6s %-6s %r' % (r['id'], r['seq'], r['qtype'], why or 'OK', (r['answer'] or '')[:70]))

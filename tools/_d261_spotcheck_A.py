# -*- coding: utf-8 -*-
"""抽验 A 型判定：看解析出的答案表与库内题干是否对得上"""
import sys, json, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import textkit

D = json.load(open(r'E:\jin\netclass\data\export\_d261_A_scan.json', encoding='utf-8'))
good = [v for v in D.values() if v.get('na', 0) >= 5 and v['na'] >= 0.5 * min(v['nq'] or 1, 40)]
print('A 型（抽样集）%d 卷' % len(good))

con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row

PICK = [v['rid'] for v in good][:3] if len(sys.argv) == 1 else [int(x) for x in sys.argv[1:]]

for rid in PICK:
    r = con.execute('SELECT name,path FROM resources WHERE id=?', (rid,)).fetchone()
    print('\n==== %s %s (%s)' % (rid, r['name'][:50], D[str(rid)]))
    qs = con.execute('SELECT seq,qtype,substr(stem,1,42) s,answer FROM questions '
                     'WHERE resource_id=? AND qtype IN ("choice","multi") ORDER BY seq LIMIT 6', (rid,)).fetchall()
    for q in qs:
        print('  seq%-4s %-6s 答案=%-4r %s' % (q['seq'], q['qtype'], q['answer'], q['s']))
    try:
        lines, _ = textkit.extract_text_lines(r['path'], r'E:\jin\netclass\data\media\_d261A', 'p%d' % rid)
    except Exception as e:
        print('  提取失败', e); continue
    st = 0
    for i, t in enumerate(lines):
        if re.search(r'参考答案|答案与解析', (t or '')):
            st = i
    print('  答案段起 %d：' % st)
    for i in range(st, min(st + 6, len(lines))):
        print('     %r' % (lines[i] or '')[:88])

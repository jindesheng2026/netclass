# -*- coding: utf-8 -*-
import sqlite3, re
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
IMG = re.compile(r'【IMG:([^】]+)】')
rows = con.execute("SELECT id, seq, qtype, stem, answer, analysis FROM questions WHERE resource_id=731505 ORDER BY seq").fetchall()
print('题数', len(rows), '卷题量', con.execute("SELECT question_count FROM resources WHERE id=731505").fetchone()[0])
for r in rows[:16]:
    stem = (r['stem'] or '').replace('\n', ' ')
    ana = (r['analysis'] or '').replace('\n', ' ')
    print('\n#%s seq%s %s  图:%s' % (r['id'], r['seq'], r['qtype'], IMG.findall((r['stem'] or '') + (r['analysis'] or ''))))
    print('  题干:', stem[:90])
    print('  答案:', (r['answer'] or '')[:40].replace('\n', ' '))
    print('  解析:', ana[:90])

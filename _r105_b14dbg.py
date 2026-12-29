# -*- coding: utf-8 -*-
import sqlite3, re
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for q in ['2171955','2172557','2172595','2172980']:
    r=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    t=(r['stem'] or '')+'\n===ANA===\n'+(r['analysis'] or '')
    opens=[m.start() for m in re.finditer('【IMG:',t)]
    closes=t.count('】')
    print(f"\n#{q} 【IMG: {len(opens)} 个, 】 {closes} 个")
    for o in opens:
        seg=t[o:o+50].replace('\n','\\n')
        print('   ',seg)
con.close()

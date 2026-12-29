# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
n_a_dun = c.execute("SELECT count(*) FROM questions WHERE pickable=1 AND substr(replace(stem,' ',''),1,2)='A、'").fetchone()[0]
n_papers = c.execute("SELECT count(DISTINCT resource_id) FROM questions WHERE pickable=1 AND substr(replace(stem,' ',''),1,2)='A、'").fetchone()[0]
n_a_dot = c.execute("SELECT count(*) FROM questions WHERE pickable=1 AND substr(replace(stem,' ',''),1,2)='A.'").fetchone()[0]
print(u'题干以「A、」开头（并列被切成选项）在池 %d 条，涉及 %d 卷' % (n_a_dun, n_papers))
print(u'题干以「A.」开头在池 %d 条' % n_a_dot)
rows = c.execute("""SELECT resource_id, count(*) n FROM questions WHERE pickable=1
                    AND substr(replace(stem,' ',''),1,2)='A、' GROUP BY resource_id ORDER BY n DESC LIMIT 15""").fetchall()
for r in rows:
    print(u'   卷 %s：%d 条' % (r[0], r[1]))

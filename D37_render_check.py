# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import app, config
app.url_for = lambda endpoint,**k: '/media/%s/%s'%(k.get('rid'),k.get('fn'))
con=sqlite3.connect(config.DB_PATH); con.row_factory=sqlite3.Row
def show(qid, label):
    r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    if not r: print(label,'不在库'); return
    html=app.render_q(r['stem'], r['resource_id'])
    cls='fig' if 'q-img fig' in html else ('eq' if 'q-img eq' in html else 'other')
    print('##',label,'qid',qid,'->',cls)
    print(html[:240].replace('\n',' '))
show(13604,'白名单目标')
show(13584,'同卷公式对照')
show(13601,'同卷折叠对照(未入白名单)')
con.close()

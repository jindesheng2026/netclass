# -*- coding: utf-8 -*-
import sqlite3

qid = 1243106
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
r = cur.execute('select * from questions where id=?', (qid,)).fetchone()
res = cur.execute('select id,name,path,subject,grade,stage,dup_of,quality from resources where id=?', (r['resource_id'],)).fetchone()
print('#%s rid=%s seq=%s qtype=%s pick=%s has_ans=%s' % (r['id'], r['resource_id'], r['seq'], r['qtype'], r['pickable'], r['has_answer']))
print('卷：%s\n路径：%s\n%s / %s' % (res['name'], res['path'], res['subject'], res['grade']))
print('\n[stem]\n%s' % r['stem'])
print('\n[options]\n%s' % (r['options'] or ''))
print('\n[answer]\n%s' % (r['answer'] or ''))
print('\n[analysis]\n%s' % (r['analysis'] or ''))
print('\n[images]\n%s' % (r['images'] or ''))
con.close()

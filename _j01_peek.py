# -*- coding: utf-8 -*-
import sqlite3

IDS = (1742895, 1913600)
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
for qid in IDS:
    r = cur.execute('select * from questions where id=?', (qid,)).fetchone()
    if not r:
        print('#%d 不存在' % qid)
        continue
    res = cur.execute('select id,name,path,subject,grade,stage,dup_of from resources where id=?', (r['resource_id'],)).fetchone()
    print('=' * 70)
    print('#%s rid=%s seq=%s qtype=%s pickable=%s has_answer=%s txt_bad=%s' % (r['id'], r['resource_id'], r['seq'], r['qtype'], r['pickable'], r['has_answer'], r['txt_bad']))
    print('卷：%s' % (res['name'] if res else '?'))
    print('路径：%s' % (res['path'] if res else '?'))
    print('题号 %s / %s' % (res['subject'] if res else '', res['grade'] if res else ''))
    print('\n[stem]\n%s' % r['stem'])
    print('\n[options]\n%s' % (r['options'] or ''))
    print('\n[answer]\n%s' % (r['answer'] or ''))
    print('\n[analysis]\n%s' % (r['analysis'] or ''))
    print('\n[images]\n%s' % (r['images'] or ''))
con.close()

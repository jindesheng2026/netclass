# -*- coding: utf-8 -*-
u"""回滚：只保留「旧题干含乱码」的回写，其余恢复原样"""
import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')
FFFD = u'\ufffd'
APPLY = '--apply' in sys.argv
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
bak = c.execute('SELECT qid, rid, payload FROM _cmap_field_bak').fetchall()
keep = rb = 0
for b in bak:
    d = json.loads(b['payload'])
    if FFFD in (d.get('stem') or ''):
        keep += 1
        continue
    rb += 1
    if APPLY:
        c.execute('UPDATE questions SET stem=?,options=?,answer=?,has_answer=?,qtype=? WHERE id=?',
                  (d['stem'], d['options'], d['answer'], d['has_answer'], d['qtype'], b['qid']))
        c.execute('DELETE FROM _cmap_field_bak WHERE qid=?', (b['qid'],))
if APPLY:
    c.commit()
print(u'备份 %d：保留(旧含乱码) %d，回滚(旧正常) %d  %s' % (len(bak), keep, rb, '已写库' if APPLY else 'dry'))
print(u'现仍含乱码在池题', c.execute("SELECT count(*) FROM questions WHERE pickable=1 AND stem LIKE '%'||char(65533)||'%'").fetchone()[0])

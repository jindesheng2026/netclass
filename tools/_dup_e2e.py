# -*- coding: utf-8 -*-
"""端到端测试：造一份与库中重复的新卷 -> 应挂起 -> 页面确认 -> 真入库"""
import sys, json, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import db, ingest, dedupe

con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
# 找一份 8-20 题、答案齐全的小卷
src = con.execute("""select r.id, r.name, r.subject, r.stage, r.grade, r.category, r.path, r.ext,
   r.size, r.mtime, r.year, r.edition, r.unit, r.is_exam, r.text_len
 from resources r where r.question_count between 8 and 20 and r.parse_status='parsed'
   and r.subject in ('数学','物理','化学')
   and (select count(*) from questions q where q.resource_id=r.id and q.answer<>'')>=8
 order by r.id desc limit 1""").fetchone()
print("源卷 #%d %s" % (src['id'], src['name']))
qs = [dict(x) for x in con.execute("select seq,qtype,stem,options,answer,analysis,points,score,images,has_answer from questions where resource_id=? order by seq", (src['id'],))]
for q in qs:
    q['options'] = json.loads(q['options'] or '[]'); q['points'] = json.loads(q['points'] or '[]')
    q['images'] = json.loads(q['images'] or '[]')
print("题数", len(qs))

newid = con.execute("select max(id)+1 from resources").fetchone()[0]
cols = ['id','path','name','ext','size','mtime','stage','grade','subject','category','edition','unit','year','is_exam','text_len']
vals = [newid, src['path'] + '.TESTDUP', '[测试]' + src['name'], src['ext'], src['size'], src['mtime'],
        src['stage'], src['grade'], src['subject'], src['category'], src['edition'], src['unit'], src['year'], src['is_exam'], src['text_len']]
con.execute("insert into resources(%s) values(%s)" % (','.join(cols), ','.join('?'*len(cols))), vals)
con.commit(); con.close()
print("新卷 id =", newid)

tag = ingest.save_questions(newid, qs, 'parsed', '测试用', 90, '中')
print("save_questions ->", tag)
print("指纹命中数（应为题数）:", sum(1 for q in qs if dedupe.fp_of(q['stem'], q['options'], q['qtype'])))

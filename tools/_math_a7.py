# -*- coding: utf-8 -*-
import sqlite3, sys, re
sys.path.insert(0, r"E:\jin\netclass")
import pick_rules
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
con.row_factory = sqlite3.Row
BASE = """from questions q join resources r on r.id=q.resource_id where r.subject='数学' and q.pickable=0
 and coalesce(trim(r.dup_of),'')='' and coalesce(r.internal_only,0)=0 and coalesce(r.category,'')<>'教辅'
 and coalesce(trim(r.stage),'') in ('小学','初中')
 and coalesce((select count(*) from pool_block pb where pb.rid=r.id and coalesce(pb.active,1)=1),0)=0"""
COND = pick_rules.cond('q','r.subject')
rows = con.execute("select q.id,q.qtype,q.stem,q.answer,length(coalesce(q.analysis,'')) la,q.images " + BASE + " and (" + COND + ")").fetchall()
print("回填滞后候选 %d 题" % len(rows))
RE_JUNK = re.compile(r'^(作答|答卷|考生|注意事项|本试卷|测试范围|考试范围|难度系数|满分|考试时间|答题时间|命题|审核)')
RE_CHAPTER = re.compile(r'(课时）|课时\)|分层练习|（解析版）|\(解析版\)|单元测试卷|知识点|第.{1,3}章)')
cat = {'无答案':0,'卷首须知':0,'章节标题':0,'正常有答案':0,'正常无答案解析':0}
ok=[]
for r in rows:
    st = (r['stem'] or '').strip(); ans=(r['answer'] or '').strip()
    if RE_JUNK.match(st): cat['卷首须知'] += 1
    elif RE_CHAPTER.search(st[:40]) and len(st) < 60: cat['章节标题'] += 1
    elif not ans: cat['无答案'] += 1
    else:
        cat['正常有答案'] += 1; ok.append(r['id'])
print("\n--- 分档")
for k,v in cat.items(): print("   %-14s %6d  %5.1f%%" % (k, v, 100.0*v/len(rows)))
print("\n真正可回填（题干正常+有答案）：%d" % len(ok))
print("\n--- 正常有答案族抽样 6 道")
for r in con.execute("select id,qtype,substr(stem,1,80) s,answer,images from questions where id in (%s) limit 6" % ','.join('?'*6), ok[:6]):
    print("   #%s [%s] %s" % (r[0], r[1], (r[2] or '').replace(chr(10),' ')))
    print("        答案:%s 图:%s" % ((r[3] or '')[:24], (r[4] or '[]')[:22]))
con.close()

import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
for qid in (6903,6904):
    r=cur.execute("""select q.id,q.qtype,q.stem,q.answer,q.has_answer,q.pickable,r.name,r.parse_status,r.quality
      from questions q join resources r on r.id=q.resource_id where q.id=?""",(qid,)).fetchone()
    print('###', r[0], r[1], 'has_answer', r[4], 'pick', r[5], r[6][:40], r[7], r[8])
    print('STEM:', (r[2] or '')[:400].replace('\n',' | '))
    print('ANS :', (r[3] or '')[:200].replace('\n',' | '))
print()
print('池内含评分标注的题', cur.execute("select count(*) from questions where pickable=1 and (stem like '%不得分%' or stem like '%错别字%' or stem like '%（_ 分%' escape '\\')").fetchone()[0])
print('池内含“（1 分）”样式', cur.execute("select count(*) from questions where pickable=1 and (stem like '%（1 分%' or stem like '%（2 分%' or stem like '%（0.5 分%')").fetchone()[0])

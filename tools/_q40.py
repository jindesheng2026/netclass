import sqlite3, time
t=time.time()
c=sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60); c.text_factory=str; cur=c.cursor()
# 先落标记 + 出池（不依赖回填，保证 cond_bad 有理由可查）
cur.execute("""update questions set cond_bad=1, cond_reason='未标科目', pickable=0
 where pickable=1 and id in (select q.id from questions q join resources r on r.id=q.resource_id
   where coalesce(trim(r.subject),'')='')""")
print('出池', cur.rowcount)
c.commit()
for r in cur.execute("select count(*) from questions where pickable=1"):
    print('池内', r)
for r in cur.execute("select count(*) from questions where cond_reason='未标科目'"):
    print('未标科目标记', r)
print('%.1f 秒' % (time.time()-t))
c.close()

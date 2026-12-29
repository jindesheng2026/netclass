import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
c=sqlite3.connect(r'E:\jin\netclass\data\app.db'); c.text_factory=str; cur=c.cursor()
print('--- 池内按资源 parse_status ---')
for r in cur.execute("""select r.parse_status,count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 group by 1 order by 2 desc"""): print('  ',r)
print('--- 池内资源名像答案卷的 ---')
for r in cur.execute("""select count(distinct r.id), count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and (r.name like '%参考答案%' or r.name like '%答案及评分%' or r.name like '%评分标准%' or r.name like '%答案与评分%')"""): print('  资源/题数', r)
print('--- 池内含评分标注题 按学科 ---')
for r in cur.execute("""select r.subject,count(*) from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and (q.stem like '%不得分%' or q.stem like '%错别字%' or q.stem like '%（1 分%' or q.stem like '%（2 分%' or q.stem like '%（0.5 分%' or q.stem like '%（1分%') group by 1 order by 2 desc"""): print('  ',r)

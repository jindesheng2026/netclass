import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=90); c.text_factory=str; cur=c.cursor()
print('question_count 不符', cur.execute("select count(*) from resources r where coalesce(r.question_count,-1)<>(select count(*) from questions q where q.resource_id=r.id)").fetchone()[0])
print('stage/grade 真冲突', cur.execute("""select count(*) from resources where coalesce(grade,'')<>'' and not (
 (stage='小学' and grade in ('一年级','二年级','三年级','四年级','五年级','六年级')) or
 (stage='初中' and grade in ('七年级','八年级','九年级')) or
 (stage='高中' and grade in ('高一','高二','高三')))""").fetchone()[0])
print('年级空 总数', cur.execute("select count(*) from resources where coalesce(grade,'')=''").fetchone()[0])

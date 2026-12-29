import sqlite3, time
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
t=time.time()
def q(sql, *a):
    return con.execute(sql, a).fetchone()[0]
print("PDF 卷数:", q("select count(*) from resources where ext='.pdf'"))
print("PDF 题数:", q("select count(*) from questions q join resources r on q.resource_id=r.id where r.ext='.pdf'"))
print("全库题数:", q("select count(*) from questions"))
print("PDF 选择题选项≠4:", q("""select count(*) from questions q join resources r on q.resource_id=r.id
   where r.ext='.pdf' and q.qtype='choice' and json_array_length(coalesce(q.options,'[]'))<>4"""))
print("全库选择题选项≠4:", q("""select count(*) from questions where qtype='choice'
   and json_array_length(coalesce(options,'[]'))<>4"""))
print("耗时 %.1fs" % (time.time()-t))

import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=120); c.text_factory=str; cur=c.cursor()
print('池内题/带答案', cur.execute("select count(*),sum(has_answer) from questions where pickable=1").fetchone())
for p in ['题型','易错点','重难点','解题技巧','考点训练','分层练习']:
    print(p, cur.execute("select count(*) from questions where pickable=1 and stem like ?",('%'+p+'%',)).fetchone()[0])
print('R22/R23 出池', cur.execute("select count(*) from questions where cond_reason like 'R2%'").fetchone()[0])

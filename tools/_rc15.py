import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("残留 ana 三、解答题:", q("select count(*) from questions where pickable=1 and analysis like '%三、解答题%'"))
print("残留 ana 四、实验探究:", q("select count(*) from questions where pickable=1 and analysis like '%四、实验探究%'"))
print("残留 ana 本题共N小题:", q("select count(*) from questions where pickable=1 and analysis like '%本题共%小题%'"))
print("卷738496 #1965878 尾:", c.execute("select substr(analysis,-60) from questions where id=1965878").fetchone()[0])

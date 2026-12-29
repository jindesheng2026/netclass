import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
q=lambda s:c.execute(s).fetchone()[0]
print("残留 三、解答题:", q("select count(*) from questions where pickable=1 and analysis like '%三、解答题%'"))
print("残留 四、实验探究:", q("select count(*) from questions where pickable=1 and analysis like '%四、实验探究%'"))
print("残留 五、解答题:", q("select count(*) from questions where pickable=1 and analysis like '%五、解答题%'"))
print("#1965878 尾:", c.execute("select substr(analysis,-70) from questions where id=1965878").fetchone()[0])
print("#1965957 尾:", c.execute("select substr(analysis,-70) from questions where id=1965957").fetchone()[0])
print("池内:", q("select count(*) from questions where pickable=1"))

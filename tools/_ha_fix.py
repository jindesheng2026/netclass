import sqlite3
con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=180)
with con:
    con.execute("update questions set has_answer=0 where has_answer=1 and coalesce(trim(answer),'')=''")
print("修正 has_answer=1 但答案空:", con.execute("select count(*) from questions where has_answer=1 and coalesce(trim(answer),'')=''").fetchone()[0])
print("全库有答案:", con.execute("select count(*) from questions where has_answer=1").fetchone()[0])
con.close()

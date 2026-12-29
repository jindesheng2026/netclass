import sqlite3
con=sqlite3.connect(r"E:\jin\netclass\data\app.db")
for pat in ("%题干混解析%","%选项重复%"):
    print(pat, con.execute("select count(*) from questions where txt_bad=1 and txt_reason like ?", (pat,)).fetchone()[0])
print("txt_bad:", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
print("pickable=0 且 txt_reason 空:", con.execute("select count(*) from questions where pickable=0 and coalesce(txt_reason,'')='' ").fetchone()[0])

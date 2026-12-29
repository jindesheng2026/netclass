import sqlite3
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
r=con.execute("select * from resources where id=737012").fetchone()
for k in r.keys():
    v=r[k]
    if k in ("path","name","ext","subject","stage","grade","chapter","unit","question_count","parse_status","text_len"):
        print(k,"=",repr(v))

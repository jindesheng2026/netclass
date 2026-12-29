import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print(c.execute("SELECT sql FROM sqlite_master WHERE name='questions'").fetchone()[0][:1200])
print("---")
for q in c.execute("SELECT id, seq, qtype, images, has_answer, pickable, kp, points, score, difficulty, sub, src_seq, is_final FROM questions WHERE resource_id=47649 ORDER BY seq LIMIT 3"):
    print(dict(q))

# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for rid in (45598, 45685, 736046, 737117, 730518):
    r = c.execute("SELECT name, subject, grade, question_count, path FROM resources WHERE id=?", (rid,)).fetchone()
    print(f"\n== [{rid}] 标{r['subject']} {r['grade'] or ''} 题{r['question_count']} | {r['name'][:50]}")
    for q in c.execute("SELECT stem FROM questions WHERE resource_id=? AND stem<>'' LIMIT 3", (rid,)):
        print("   ", (q["stem"] or "")[:110].replace("\n", " "))

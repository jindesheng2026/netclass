# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
for rid in (13167,13170,45522,16724,29389,45685,20058,730518):
    r = c.execute("SELECT id,name,subject,question_count,dup_of,parse_status FROM resources WHERE id=?", (rid,)).fetchone()
    print(f"[{r['id']}] 标{r['subject']} 题{r['question_count']} dup_of={r['dup_of']} 状态={r['parse_status']} | {r['name'][:44]}")

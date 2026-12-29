# -*- coding: utf-8 -*-
import sys, os, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
r = c.execute("SELECT * FROM resources WHERE id=738609").fetchone()
print("状态:", r["parse_status"], "| 题数", r["question_count"], "| 答案", r["answer_count"], "| 质量", r["quality"])
print("科目/学段:", r["subject"], r["stage"], r["grade"], "| ext", r["ext"], "| dup_of", r["dup_of"])
print("path:", r["path"], "| 存在", os.path.exists(r["path"]))
print("parse_msg:", r["parse_msg"])
print("\n库内题目分布:")
for row in c.execute("""SELECT qtype, sub, COUNT(*) n, SUM(has_answer) ans, SUM(pickable) pk
                        FROM questions WHERE resource_id=738609 GROUP BY qtype, sub ORDER BY n DESC"""):
    print(f"   {row['qtype']:<6} {row['sub'] or '-':<8} 共{row['n']:>3} 有答案{row['ans'] or 0:>3} 可抽{row['pk'] or 0:>3}")
print("\n首尾题 seq:")
for row in c.execute("SELECT seq,qtype,has_answer,length(stem) L,substr(stem,1,60) s FROM questions WHERE resource_id=738609 ORDER BY seq LIMIT 3"):
    print("  ", row["seq"], row["qtype"], "ans=", row["has_answer"], row["L"], row["s"].replace("\n"," "))
for row in c.execute("SELECT seq,qtype,has_answer,length(stem) L,substr(stem,1,60) s FROM questions WHERE resource_id=738609 ORDER BY seq DESC LIMIT 3"):
    print("  ", row["seq"], row["qtype"], "ans=", row["has_answer"], row["L"], row["s"].replace("\n"," "))

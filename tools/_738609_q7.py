# -*- coding: utf-8 -*-
import sys, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
print("=== 737609? 核对：738609 的 工艺流程/科普阅读 待补题")
for row in c.execute("""SELECT id, seq, sub, has_answer, length(stem) L, stem, answer
                        FROM questions WHERE resource_id=738609 AND sub IN ('工艺流程','科普阅读')
                        ORDER BY sub, seq"""):
    print(f"\n[#{row['seq']} {row['sub']} ans={row['has_answer']} {row['L']}字] id={row['id']}")
    print("  stem:", (row['stem'] or '')[:150].replace("\n"," "))
    print("  ans :", (row['answer'] or '')[:60].replace("\n"," "))

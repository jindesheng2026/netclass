# -*- coding: utf-8 -*-
"""回填质量人工核对：原卷答案段 vs 库内补进的答案"""
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
IDS = [int(x) for x in sys.argv[1:]] or []
if not IDS:
    # 各科挑一卷补得多的
    for subj in ("英语", "语文", "生物", "地理"):
        row = c.execute("""SELECT r.id, r.name, r.question_count, r.answer_count FROM resources r
             WHERE r.subject=? AND r.parse_status='parsed' AND r.answer_count BETWEEN 10 AND 60
               AND r.id IN (SELECT resource_id FROM questions WHERE has_answer=1)
             ORDER BY r.answer_count DESC LIMIT 1""", (subj,)).fetchone()
        IDS.append(row["id"])

for rid in IDS:
    r = c.execute("SELECT id,name,subject,path,question_count,answer_count FROM resources WHERE id=?", (rid,)).fetchone()
    print("\n" + "=" * 70)
    print("#%d %s %s  题%d 答案%d" % (rid, r["subject"], r["name"][:44], r["question_count"], r["answer_count"]))
    try:
        lines, _ = extract_text_lines(r["path"], media_dir=None, prefix='r')
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    except Exception as e:
        print("  抽文失败", e)
        lines = []
    # 找答案段起点
    st = None
    for i, ln in enumerate(lines):
        if re.match(r'^\s*(参考答案|答案与解析|参考答案与解析|答案)', ln) and i > len(lines) * 0.3:
            st = i
            break
    print("--- 原卷答案段（前 12 行）---")
    if st is None:
        print("  (没找到独立答案段)")
    else:
        for ln in lines[st:st + 12]:
            print("  |", ln.strip()[:90])
    print("--- 库内前 4 题 ---")
    for q in c.execute("SELECT seq,qtype,substr(stem,1,58) s,substr(answer,1,58) a,has_answer FROM questions WHERE resource_id=? ORDER BY seq LIMIT 4", (rid,)):
        print("  第%-3s %-6s 答[%s] %s" % (q["seq"], q["qtype"], "有" if q["has_answer"] else "无", q["a"].replace("\n", " ")))
        print("       题:", q["s"].replace("\n", " "))

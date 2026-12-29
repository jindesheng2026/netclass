# -*- coding: utf-8 -*-
"""核对回填：只看「有独立答案段」的卷，把原文答案行与库内答案并排"""
import sqlite3, sys, os, re, csv
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
from textkit import extract_text_lines

E = r"data\export"
sc = {int(r["rid"]): r for r in csv.DictReader(open(os.path.join(E, "答案漏抓_扫描.csv"), encoding="utf-8-sig"))}
mf = [r for r in csv.DictReader(open(os.path.join(E, "答案回填_明细.csv"), encoding="utf-8-sig"))
      if int(r["filled"] or 0) >= 8 and sc.get(int(r["rid"]), {}).get("verdict") == "strong"]
mf.sort(key=lambda r: -int(r["filled"]))
print("有独立答案段且补回>=8 的卷:", len(mf))

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
NUM = re.compile(r'^\s*[（(]?\s*(\d{1,3})\s*[.、．]')

for r in mf[:3]:
    rid = int(r["rid"])
    res = c.execute("SELECT name,path,subject,question_count,answer_count FROM resources WHERE id=?", (rid,)).fetchone()
    print("\n" + "=" * 70)
    print("#%d %s %s 题%d 答案%d 本次补%d" % (rid, res["subject"], res["name"][:40], res["question_count"], res["answer_count"], int(r["filled"])))
    lines, _ = extract_text_lines(res["path"], media_dir=None, prefix='r')
    lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
    st = None
    for i, ln in enumerate(lines):
        if re.match(r'^\s*(参考答案|答案与解析|参考答案与解析|答案及解析|答案)', ln) and i > len(lines) * 0.3:
            st = i
            break
    print("--- 原文答案段 20 行 ---")
    for ln in lines[st:st + 20]:
        t = ln.strip()
        if t:
            print("  |", t[:95])
    print("--- 库内对应题 ---")
    for q in c.execute("SELECT seq,substr(stem,1,40) s,substr(answer,1,50) a,has_answer FROM questions WHERE resource_id=? ORDER BY seq LIMIT 6", (rid,)):
        print("  第%-3s 答[%s] %-50s | 题:%s" % (q["seq"], "有" if q["has_answer"] else "无", q["a"].replace("\n", " "), q["s"].replace("\n", " ")))

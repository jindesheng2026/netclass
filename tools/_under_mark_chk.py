# -*- coding: utf-8 -*-
"""复核 answerfile 名单：名字不含「答案/解析/全解/参考答案」的卷，抽正文判断是不是答案文件。"""
import os, sys, json, csv, re, sqlite3
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, textkit

KW = ("答案", "解析", "全解", "解答", "详解", "参考答案", "answer")
QA = re.compile(r"^\s*(\d{1,3})\s*[．.、:：]\s*(.{2,60})$")
QNUM = re.compile(r"^\s*(\d{1,3})\s*[．.、]")

rows = [r for r in csv.DictReader(open(r"data\export\欠切_汇总.csv", encoding="utf-8-sig"))
        if r["verdict"] == "answerfile"]
sus = [r for r in rows if not any(k in (r["name"] or "").lower() for k in KW)]
print("answerfile %d 卷，其中名字不含答案关键词 %d 卷\n" % (len(rows), len(sus)))
for r in sus:
    rid = int(r["rid"])
    rec = db.q1("SELECT path,name,ext,question_count FROM resources WHERE id=?", (rid,))
    obj = dict(rec)
    lines = [x if isinstance(x, str) else "".join(map(str, x)) for x in textkit.extract_text_lines(obj["path"], obj["ext"])]
    head = [l.strip() for l in lines if l.strip()][:80]
    qn = sum(1 for l in head if QNUM.match(l))
    qa = sum(1 for l in head if QA.match(l))
    ans_kw = sum(1 for l in lines if "【答案】" in l or l.strip().startswith("答案：") or "【解析】" in l)
    print("%-7s %-52s | 题号行%d 题号+短答%d 答案词%d | %s"
          % (rid, (obj["name"] or "")[:52], qn, qa, ans_kw, (head[0][:46] if head else "")))
    for l in head[1:4]:
        print("            ", l[:100])

# -*- coding: utf-8 -*-
"""复核 170 卷 answerfile：统计正文行数、是否整篇一行、试卷结构词、答案词，重新分型。"""
import os, sys, json, csv, re
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
import db, textkit

rows = [r for r in csv.DictReader(open(r"data\export\欠切_汇总.csv", encoding="utf-8-sig"))
        if r["verdict"] == "answerfile"]
PAPER = ("试卷", "试题", "考试", "测试", "检测", "练习", "月考", "期中", "期末", "模拟", "学业水平",
         "答题卡", "一、选择题", "一、单选题", "单选题", "选择题")
ANS = ("参考答案", "答案", "解析", "详解", "评分标准", "【答案】", "答：")
out = []
for r in rows:
    rid = int(r["rid"])
    rec = dict(db.q1("SELECT path,name,ext FROM resources WHERE id=?", (rid,)))
    try:
        lines = [x if isinstance(x, str) else "".join(map(str, x))
                 for x in textkit.extract_text_lines(rec["path"], rec["ext"])]
    except Exception as e:
        lines = []
    L = [l.strip() for l in lines if l and l.strip()]
    n = len(L)
    txt = "".join(L)
    paper_kw = sum(txt.count(k) for k in PAPER)
    ans_kw = sum(txt.count(k) for k in ANS)
    bak_kw = txt.count("答题卡") + txt.count("姓  名") + txt.count("准考证号")
    kind = "?"
    if n <= 3:
        kind = "抽取失败(整篇一行)"
    elif bak_kw >= 2 and paper_kw and ans_kw < 3:
        kind = "答题卡"
    elif "参考答案" in txt[:200] or txt.strip().startswith("答案"):
        kind = "答案文件"
    elif paper_kw >= 8 and ans_kw <= paper_kw * 0.15:
        kind = "其实是试卷"
    elif ans_kw > paper_kw * 0.5:
        kind = "答案/解析为主"
    else:
        kind = "判不清"
    out.append({"rid": rid, "name": rec["name"], "lines": n, "chars": len(txt),
                "paper_kw": paper_kw, "ans_kw": ans_kw, "bak_kw": bak_kw, "kind": kind,
                "head": txt[:60]})
from collections import Counter
c = Counter(x["kind"] for x in out)
json.dump(out, open(r"data\export\欠切_answerfile复核.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
S = []
S.append("170 卷复核分型: " + str(dict(c)))
for k in c:
    S.append("\n-- %s %d" % (k, c[k]))
    for x in [y for y in out if y["kind"] == k][:8]:
        S.append("   %-7s 行%-5d 试卷词%-4d 答案词%-4d 卡%-2d %s" % (x["rid"], x["lines"], x["paper_kw"],
                 x["ans_kw"], x["bak_kw"], (x["name"] or "")[:40]))
open(r"data\_re_summary.txt", "w", encoding="utf-8").write("\n".join(S))

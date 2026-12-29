# -*- coding: utf-8 -*-
"""题干-解析变量不自洽扫描（只读 dry）：题干出现的数学变量，解析演算式完全缺失。
保守低误报信号：正常题解析会用到题干全部变量；题干有 c 而解析只演 a/b 属错位嫌疑。
排除 choice（选项自带变量）、图 token 内字母。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

LET = re.compile(u"[a-z𝑎𝑏𝑐𝑑𝑒𝑓𝑔ℎ𝑖𝑗𝑘𝑙𝑚𝑛𝑜𝑝𝑞𝑟𝑠𝑡𝑢𝑣𝑤𝑥𝑦𝑧αβγδεζηθικλμνξοπρστυφχψω]")
# 单位/常用非变量字母排除
STOP = set(u"ab")  # 几何点 A/B 大写已排除；小写 a/b 常为边长，保留观察

def vars_of(s):
    s = qa.IMG_RE.sub("", s or "")
    return set(LET.findall(s))

buck = collections.Counter(); rows = []
n = 0
for r in con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions"):
    subj = smap.get(r["resource_id"], "")
    if u"数学" not in subj or r["qtype"] == u"choice":
        n += 1; continue
    Vs = vars_of(r["stem"]); Va = vars_of(r["analysis"])
    if len(Vs) < 2 or not Va:
        n += 1; continue
    missing = Vs - Va
    if missing:
        buck["在池" if r["pickable"] == 1 else "池外"] += 1
        if len(rows) < 300:
            rows.append((r["id"], r["qtype"], r["pickable"], "".join(sorted(missing)),
                         "".join(sorted(Vs)), "".join(sorted(Va)),
                         (r["stem"] or "")[:50].replace("\n", " ")))
    n += 1

print("扫描", n, "| 变量错位题", sum(buck.values()), dict(buck))
for x in rows[:25]:
    print("  ", x[0], x[1], "pk", x[2], "缺", x[3], "| 题干", x[4], "解析", x[5], "|", x[6])
with open(os.path.join(ROOT, "data", "export", "d508_var_mismatch.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid", "qtype", "pickable", "missing", "stem_vars", "anl_vars", "stem"]); w.writerows(rows)
con.close()

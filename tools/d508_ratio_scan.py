# -*- coding: utf-8 -*-
"""比例/分式求值塌陷族粗扫（只读 dry）。
特征：源卷上下分式被抽成单行碎片——已知比例条件残缺、求比式碎片堆题干尾行、
答案为多行短碎片、解析分式断裂。分层统计并抽样导出。"""
import sqlite3, sys, os, re, collections, csv
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
sys.path.insert(0, ROOT); import qa

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
smap = {r[0]: (r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}

RATIO_WORD = re.compile(u"(比例|分式|比值|设\s*k|设\s*𝑘|a:b|𝑎:𝑏|连比|化简求值|代数式求值)")
# 题干尾行：纯代数碎片（变量字母+运算符+数字），无问号/填空线/汉字
TAIL_FRAG = re.compile(u"^[\\s𝑎-𝑧a-zA-Z𝑐𝑏𝑎0-9＋+−-−×÷·/()（）]+$")
ALG_VAR = re.compile(u"[𝑎-𝑧a-zA-Z]")
SHORT_LINE = re.compile(u"^[\\s0-9𝑎-𝑧a-zA-Z/．.]+$")

def ans_frag(ans):
    if not ans or u"\n" not in ans: return False
    lines = [l.strip() for l in ans.split(u"\n") if l.strip()]
    if len(lines) < 2: return False
    return all(len(l) <= 4 for l in lines)

buck = collections.Counter(); rows = []
n = 0
for r in con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,pickable FROM questions"):
    subj = smap.get(r["resource_id"], "")
    if u"数学" not in subj:
        n += 1; continue
    stem, ans, anl = r["stem"] or "", r["answer"] or "", r["analysis"] or ""
    if not RATIO_WORD.search(stem + anl):
        n += 1; continue
    tags = []
    if ans_frag(ans): tags.append("ANS_FRAG")
    # 题干尾行代数碎片
    sl = [l.strip() for l in stem.split(u"\n") if l.strip()]
    if sl and TAIL_FRAG.match(sl[-1]) and ALG_VAR.search(sl[-1]) and u"？" not in stem and u"?" not in stem:
        tags.append("STEM_TAIL_FRAG")
    # 解析单字母行/单数字行交错（分式断裂）
    al = [l.strip() for l in anl.split(u"\n") if l.strip()]
    one = [l for l in al if len(l) <= 2 and SHORT_LINE.match(l)]
    if len(one) >= 3: tags.append("ANL_BREAK")
    if tags:
        for t in tags: buck[t] += 1
        buck["题"] += 1
        if len(rows) < 300:
            rows.append((r["id"], r["qtype"], r["pickable"], ",".join(tags),
                         stem[:55].replace("\n", " "), ans[:20].replace("\n", "/")))
    n += 1

print("扫描", n, "| 命中题", buck["题"], "| 分层", {k: v for k, v in buck.items() if k != "题"})
for x in rows[:25]:
    print("  ", x[0], x[1], "pk", x[2], x[3], "|", x[4], "| ans:", x[5])
with open(os.path.join(ROOT, "data", "export", "d508_ratio_scan.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid", "qtype", "pickable", "tags", "stem", "ans"]); w.writerows(rows)
con.close()

# -*- coding: utf-8 -*-
# D518 二次收紧：空壳/双缺候选分桶 dry（不写库）
import sys, os, re, sqlite3, collections
ROOT = r"E:\jin\netclass"
sys.path.insert(0, ROOT)
import qa

con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

res = qa.close_gate(con, ledger=None, apply_=False)
drop = res["drop"]
print("close_gate drop:", len(drop), " stale:", len(res["stale"]))
fc = collections.Counter(x[2] for x in drop)
for f, n in fc.most_common():
    print("  drop %-18s %d" % (f, n))

# 操作题/动作题关键词：答案本就是图或动作，文本答案壳属正常
ACT = re.compile(
    u'画|作一作|作|连线|连一连|圈|涂|摆|折|量|剪|拼|在图上|画一画|补全|补画|'
    u'动手|选择正确|把.*圈|描|涂一涂|分一分|说一说|读一读|写一写|排一排|搭一搭|'
    u'填一填|画线段|画出|作图|在下面方格|方格纸|示意图|示意图')

def nz(s): return (s or "").strip()

# 在池双缺候选：answer 为空/空壳/残片 且 analysis 为空或短(<30)
rows = con.execute(
    "SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1"
).fetchall()
ans_shell = re.compile(u'[(（]\\s*[1-9]\\s*[)）]')
tail_frag = re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')

cand = []
for r in rows:
    a = nz(r["answer"]); an = nz(r["analysis"]); st = nz(r["stem"])
    if len(st) < 6:
        continue
    ans_bad = (not a) or (not ans_shell.sub(u"", a).strip()) or (tail_frag.search(a) and not re.search(u'[0-9)）。°%]$', a))
    anl_bad = (not an) or len(an) < 30
    if ans_bad and anl_bad:
        act = bool(ACT.search(st))
        cand.append((r["id"], r["resource_id"], r["qtype"], act, len(an), st[:50].replace("\n", " "), a[:18]))

op = [x for x in cand if x[3]]
nop = [x for x in cand if not x[3]]
print("\n双缺候选总数:", len(cand), " 操作题(保留):", len(op), " 非操作题(真坏候选):", len(nop))

# 非操作题按 qtype 分布
qc = collections.Counter(x[2] for x in nop)
print("非操作题 qtype 分布:", dict(qc.most_common()))

print("\n--- 非操作题抽样 40 ---")
for x in nop[:40]:
    print("  #%d rid=%s q=%s 解析长=%d 答:%s 干:%s" % (x[0], x[1], x[2], x[4], x[6], x[5]))

print("\n--- 操作题抽样 20（确认是正常误报）---")
for x in op[:20]:
    print("  #%d rid=%s q=%s 解析长=%d 答:%s 干:%s" % (x[0], x[1], x[2], x[4], x[6], x[5]))

con.close()

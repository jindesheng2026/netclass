# -*- coding: utf-8 -*-
"""池外存量体检 v2：在 qa.check_q 之外再加 5 条「回池前必查」判据，
统计 14 万候选里有多少能安全放回池。只读（--apply 才会写库）。
用法：python tools/pool_backfill_probe2.py [--limit N] [--apply] [--csv]
"""
import sys, os, re, sqlite3, csv, datetime, time
from collections import Counter

sys.path.insert(0, r"E:\jin\netclass")
import qa

# 磁盘 stat 太慢（14 万次）：图片缺失检查本轮回池前跳过，
# 回池后由日常 qa 扫描补打 img_missing。
qa.STRUCTURAL = [t for t in qa.STRUCTURAL if t[1] != "img_missing"]

DB = r"E:\jin\netclass\data\app.db"
LIMIT = None
for i, a in enumerate(sys.argv):
    if a == "--limit":
        LIMIT = int(sys.argv[i + 1])
APPLY = "--apply" in sys.argv
WRITECSV = "--csv" in sys.argv

# ---- P1 空壳选项 ----
SHELL_OPT = re.compile(r"(?:^|\s)[A-DＡ-Ｄ]\s*[．.、]\s*(?=[A-DＡ-Ｄ]\s*[．.、]|$|\s{2,})")
# ---- P2 题干混入讲解块 ----
EXPLAIN = re.compile(r"思路分析|名师详解|考点点拨|【解析】|【分析】|解析[:：]|答案详解|【点评】|点评[:：]|试题解析|解题思路")
# ---- P3 教案/讲义 ----
TEACH = re.compile(r"知识点[一二三四五六七八九十\d]|考点梳理|方法归纳|经典例[题析]|变式训练|课时作业|教学[设计目标]|重难点|学习目标|知识讲解")
# ---- P4 题型答案错配 ----
LET = re.compile(r"^[A-DＡ-Ｄ]$")
# ---- P5 公式塌陷：连串孤立单字符行 或 拉丁乱码 ----
MOJI = re.compile(r"[àáâãäåæçèéêëìíîïñòóôõöøùúûüýÿœ]{2,}|[éæöùêëï]{2,}")
FRAG = re.compile(r"(?m)^[\s　]*((?:[0-9][\s　]*){1,4})$")

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

BASE = """from questions q where q.pickable=0 and q.has_answer=1 and q.opts_bad=0 and q.txt_bad=0
 and not exists(select 1 from quality_flags f where f.qid=q.id and f.active=1)"""
rows = con.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
 q.has_answer,q.pickable """ + BASE + " order by random()").fetchall()
if LIMIT:
    rows = rows[:LIMIT]
print("候选", len(rows), flush=True)

def extra_flags(q):
    out = []
    stem = q.get("stem") or ""
    opts = q.get("options") or ""
    ans = (q.get("answer") or "").strip()
    # P1：题干里 A．B．C．D． 连着出现且中间没有内容
    if len(SHELL_OPT.findall(stem)) >= 3:
        out.append("shell_opt")
    elif opts and len(re.findall(r"[A-DＡ-Ｄ]\s*[．.、]\s*[^\nA-D]{0,2}(?:\n|$)", opts)) >= 3:
        out.append("shell_opt")
    # P2：题干前 85% 出现讲解块
    m = EXPLAIN.search(stem)
    if m and m.start() < len(stem) * 0.85 and len(re.sub(r"\s", "", stem)) > 60:
        out.append("stem_explain")
    # P3：教案/讲义
    if TEACH.search(stem) and len(re.sub(r"\s", "", stem)) > 80:
        out.append("teach_doc")
    # P4：答案与题型错配
    if q.get("qtype") == "solve" and LET.match(ans):
        out.append("ans_type_mismatch")
    # P5：公式塌陷
    if MOJI.search(stem):
        out.append("moji")
    elif len(FRAG.findall(stem)) >= 3:
        out.append("frag_lines")
    # P6：极短且不成句的碎片（无图兜底）
    flat = re.sub(r"\s", "", stem)
    if len(flat) < 25 and "【IMG:" not in stem and re.search(r"[（）()]|＝|=|倒数是|化简|计算", flat):
        out.append("short_frag")
    return out

c = Counter()
verdicts = []
t0 = time.time()
for k, r in enumerate(rows):
    q = dict(r)
    try:
        qa_flags = [f[0] for f in qa.check_q(q)]
    except Exception:
        c["ERR"] += 1
        continue
    block = [n for n in qa_flags if n in qa.GATE_BLOCK]
    keep = [n for n in qa_flags if n not in qa.GATE_BLOCK]
    ex = extra_flags(q)
    if block:
        v = "BLOCK"
    elif ex:
        v = "EXTRA_BAD"
    elif keep:
        v = "KEEP"
    else:
        v = "SAFE"
    c[v] += 1
    for e in ex:
        c["x_" + e] += 1
    if block:
        c["b_" + block[0]] += 1
    verdicts.append((q["id"], q["resource_id"], v, "/".join(qa_flags + ex)))
    if (k + 1) % 25000 == 0:
        print("  ", k + 1, "%.0fs" % (time.time() - t0), flush=True)

print("--- 结论", flush=True)
for k2, v in c.most_common(30):
    print("  %-28s %6d" % (k2, v), flush=True)
print("SAFE 可安全回池", c["SAFE"], "KEEP 带提示可回池", c["KEEP"],
      "EXTRA_BAD 新增判据拦下", c["EXTRA_BAD"], "BLOCK 门禁拦下", c["BLOCK"], flush=True)

f = r"E:\jin\netclass\data\export\pool_backfill2_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
if WRITECSV:
    with open(f, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        w.writerow(["qid", "rid", "verdict", "flags"])
        w.writerows(verdicts)
    print("清单", f, flush=True)

if APPLY:
    ids = [x[0] for x in verdicts if x[2] in ("SAFE", "KEEP")]
    now = datetime.datetime.now().isoformat(timespec="seconds")
    n = 0
    for i in range(0, len(ids), 500):
        ch = ids[i:i + 500]
        n += con.execute("update questions set pickable=1 where id in (%s)" % ",".join("?" * len(ch)), ch).rowcount
    con.commit()
    print("APPLY 回池", n, flush=True)
    q1 = lambda s: con.execute(s).fetchone()[0]
    print("在池", q1("select sum(pickable) from questions"),
          "| 在池带flag", q1("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""), flush=True)
con.close()
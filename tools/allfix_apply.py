# -*- coding: utf-8 -*-
"""全库规则修复（低风险，备份+OUTFIX 留痕）。
1. r03_qtype_wrong：fill/judge 题干无填空位、纯问句、答案整段过程 → qtype 改 solve。
2. img_head：IMG 断头 token 完整扩展名 + media 落地 → 补闭合 】。
3. r04_ana_dup：解析完全相同整句（≥12字）重复只保留首次。
连库读完整字段终核，不依赖截断 CSV。用法：--dry | --apply
"""
import sqlite3, csv, os, re, sys, time, glob

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export"); MEDIA = os.path.join(ROOT, "data", "media")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory = sqlite3.Row

BLANK = re.compile(r"_{2,}|＿{2,}|\(\s*\)|（\s*）")
R3_PROC = re.compile(r"解：|答：|故答案为|证明：|分析：")
R3_QEND = re.compile(r"求[^。？?]{0,30}[？?。]|证明[^。]{0,30}。|计算[^。]{0,30}。|说明理由|写出[^。]{0,20}")
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
SPLIT = re.compile(r"([。；;！？!?\n．.])")
now = time.strftime("%Y-%m-%d %H:%M:%S")

# 读 allscan 清单
def latest(pat):
    f = sorted(glob.glob(os.path.join(EXP, pat)))
    return f[-1] if f else None

block_f = latest("allscan_block_*.csv"); fix_f = latest("allscan_fix_*.csv")
block_rows = list(csv.DictReader(open(block_f, encoding="utf-8-sig")))
fix_rows = list(csv.DictReader(open(fix_f, encoding="utf-8-sig")))

# ---- 1. r03 改 solve ----
r03_plan = []
for r in block_rows:
    if "r03_qtype_wrong" not in r["flags"]: continue
    d = con.execute("SELECT id,qtype,stem,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d: continue
    st, an = d["stem"] or "", d["answer"] or ""
    if d["qtype"] not in ("fill", "judge"): continue
    if BLANK.search(st): continue                      # 有填空位，不是题型判错
    if not R3_QEND.search(st.strip()[-60:]): continue  # 非问句结尾
    if not R3_PROC.search(an): continue                # 答案非整段过程
    r03_plan.append((d["id"], d["qtype"], "solve"))
print("r03 改 solve", len(r03_plan))

# ---- 2. img_head 补闭合 ----
img_plan = []
for r in fix_rows:
    if "img_head" not in r["flags"]: continue
    d = con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d: continue
    rid = d["resource_id"]; changed = {}; backup = {}
    for f in ("stem", "options", "answer", "analysis"):
        v = d[f]
        if not isinstance(v, str) or "【IMG:" not in v: continue
        def sub(mo):
            tok = mo.group(1)
            if not EXT.search(tok): return mo.group(0)
            if not os.path.exists(os.path.join(MEDIA, str(rid), tok)): return mo.group(0)
            return "【IMG:%s】" % tok
        nv = HEAD_OPEN.sub(sub, v)
        if nv != v: changed[f] = nv; backup[f] = v
    if changed: img_plan.append((d["id"], rid, backup, changed))
print("img_head 可补闭合", len(img_plan))

# ---- 3. r04 解析整句去重 ----
def dedup(t):
    parts = SPLIT.split(t); seen = set(); out = []; dropped = 0
    for k in range(0, len(parts) - 1, 2):
        s = parts[k]; sep = parts[k+1] if k+1 < len(parts) else ""
        key = s.strip()
        if len(key) >= 12:
            if key in seen: dropped += 1; continue
            seen.add(key)
        out.append(s + sep)
    return "".join(out), dropped

r04_plan = []
for r in block_rows:
    if "r04_ana_dup" not in r["flags"]: continue
    d = con.execute("SELECT id,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d or not d["analysis"]: continue
    nv, dropped = dedup(d["analysis"])
    if dropped > 0 and len(nv) >= 20 and nv != d["analysis"]:
        r04_plan.append((d["id"], d["analysis"], nv, dropped))
print("r04 可去重", len(r04_plan), "去重句数", sum(x[3] for x in r04_plan))

if not APPLY:
    print("\n--- r03 预览 ---")
    for qid, old, new in r03_plan: print("  ", qid, old, "->", new)
    print("--- img 预览前5 ---")
    for qid, rid, b, c in img_plan[:5]:
        for f, nv in c.items(): print("  ", qid, f, repr(nv[:50]))
    print("--- r04 预览前5 ---")
    for qid, old, nv, d in r04_plan[:5]: print("  ", qid, "去", d, "句")
    print("\nDRY（未写库）"); con.close(); sys.exit(0)

con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
n3 = ni = n4 = 0
for qid, old, new in r03_plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (qid, None, "r03_qtype", "qtype", old, now))
    con.execute("UPDATE questions SET qtype=? WHERE id=?", (new, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, None, "OUTFIX", "r03_qtype", "fill/judge 整段过程改 solve", 2, now))
    n3 += 1
for qid, rid, backup, changed in img_plan:
    for f, nv in changed.items():
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                    (qid, rid, "img_close", f, backup[f], now))
        con.execute(f"UPDATE questions SET {f}=? WHERE id=?", (nv, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, rid, "OUTFIX", "img_close", "补全 IMG 标记闭合", 2, now))
    ni += 1
for qid, old, nv, dropped in r04_plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (qid, None, "r04_dedup", "analysis", old, now))
    con.execute("UPDATE questions SET analysis=? WHERE id=?", (nv, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, None, "OUTFIX", "r04_dedup", f"解析去重 {dropped} 句", 2, now))
    n4 += 1
con.commit()
print("已改题型", n3, "补闭合", ni, "解析去重", n4)
con.close()

# -*- coding: utf-8 -*-
"""第七轮遗留规则修复：analysis_mixed 清解析尾 + img_head clean 补闭合。

两类低风险修复（不改题干/选项/答案实质）：
  1. analysis_mixed：从「题型X」起截断 analysis，保留本题讲解前段。
  2. img_head clean：断头 token 完整且 media 落地，补闭合 】。
写库前备份到 _outside_fix_bak，q_review_log 记 OUTFIX。用法：--dry | --apply
"""
import sqlite3, csv, os, re, sys, time, json

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
DB = os.path.join(ROOT, "data", "app.db"); MEDIA = os.path.join(ROOT, "data", "media")
APPLY = "--apply" in sys.argv
con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

TM = re.compile(r"题型\s*[一二三四五六七八九十]+")
SRC = re.compile(r"（\s*20\d{2}\s*[·.]")
HEAD_OPEN = re.compile(r"【IMG:([A-Za-z0-9_.-]+)(?!】)")
EXT = re.compile(r"\.(png|wmf|emf|jpg|jpeg|gif|bmp)$", re.I)
now = time.strftime("%Y-%m-%d %H:%M:%S")

# ---- 1. analysis_mixed 清尾 ----
mixed = list(csv.DictReader(open(os.path.join(EXP, "fix_mixed_dry.csv"), encoding="utf-8-sig")))
mixed_plan, mixed_drop = [], []
for r in mixed:
    d = con.execute("SELECT id,resource_id,analysis FROM questions WHERE id=?", (r["qid"],)).fetchone()
    if not d: continue
    a = d["analysis"] or ""
    m = TM.search(a)
    if not m:
        mixed_drop.append((r["qid"], "无题型标记")); continue
    head = a[:m.start()].strip()
    if len(head) < 15 or TM.search(head) or len(SRC.findall(head)) > 1:
        mixed_drop.append((r["qid"], "前段不达标")); continue
    mixed_plan.append((d["id"], d["resource_id"], a, head))

print("mixed 可清尾", len(mixed_plan), "剔除", len(mixed_drop))

# ---- 2. img_head clean 补闭合 ----
ih = [r for r in csv.DictReader(open(os.path.join(EXP, "fix_imghead_audit.csv"), encoding="utf-8-sig"))
      if r["kind"] == "clean"]
img_plan = []
for r in ih:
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
        if nv != v:
            changed[f] = nv; backup[f] = v
    if changed:
        img_plan.append((d["id"], rid, backup, changed))

print("img_head 可补闭合", len(img_plan))

if not APPLY:
    print("\n--- mixed 预览（前5）---")
    for qid, rid, old, new in mixed_plan[:5]:
        print(f"  {qid} 前段{len(new)} 尾去{len(old)-len(new)}: ...{new[-40:]}")
    print("--- img 预览（前5）---")
    for qid, rid, backup, changed in img_plan[:5]:
        for f, nv in changed.items():
            print(f"  {qid} {f}: {nv[:60]!r}")
    print("\nDRY（未写库）")
    con.close(); sys.exit(0)

con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")

nm = 0
for qid, rid, old, new in mixed_plan:
    con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                (qid, rid, "mixed_tail", "analysis", old, now))
    con.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, rid, "OUTFIX", "mixed_tail",
                                              "截断解析尾部串入的下一题", 2, now))
    nm += 1
    if nm % 200 == 0: con.commit()

ni = 0
for qid, rid, backup, changed in img_plan:
    for f, nv in changed.items():
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                    (qid, rid, "img_close", f, backup[f], now))
        con.execute(f"UPDATE questions SET {f}=? WHERE id=?", (nv, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""", (qid, rid, "OUTFIX", "img_close",
                                              "补全 IMG 标记闭合", 2, now))
    ni += 1
con.commit()
print("已清尾", nm, " 已补闭合", ni)

# 复核：修复后残留断头 / 解析串题
left_head = 0
for qid, rid, backup, changed in img_plan:
    d = con.execute("SELECT stem,options,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    for f in ("stem", "options", "answer", "analysis"):
        v = d[f] or ""
        left_head += v.count("【IMG:") - len(re.findall(r"【IMG:[^】\n]{1,160}】", v))
print("补闭合后残留断头", left_head)
con.close()

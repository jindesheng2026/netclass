# -*- coding: utf-8 -*-
"""stem_long 在池 468 条收口
判据（按优先级）：
 A 有起点 p（（N）阅读/材料/回答/根据、完成N-M题、行首 N．且 N>seq）
   keep=n(s[:p])
   keep<60            -> 出池 stem_long_frag（前一问碎末 + 下一篇全文）
   60<=keep<1200      -> 截断保留（清 flag）
   keep>=1200         -> 本题本身长材料，保留 warn
 B 无起点
   含教案词            -> 出池
   含答案标记          -> 出池
   含作文/写作要求      -> 清 flag（合法）
   （N）小问 >=3       -> 清 flag（合法题组）
   行内 N．/N、>=3 次  -> 出池（多题/词表混排）
   其余               -> 清 flag（无法判定，按长材料合法处理，可回溯）
用法：python tools/stemlong_close.py [--apply]
"""
import sqlite3, re, sys, datetime, csv, os

DB = r"E:\jin\netclass\data\app.db"
APPLY = "--apply" in sys.argv
now = datetime.datetime.now().isoformat(timespec="seconds")

def n(s): return len(re.sub(r"\s+", "", s or ""))

H1 = re.compile(r"[（(][一二三四五六七八九十][)）]\s*(阅读|材料|回答|根据)")
H2 = re.compile(r"完成\s*\d+\s*[-—~－至]\s*\d+\s*题")
H3 = re.compile(r"(?m)^\s*(\d{1,2})\s*[．、\.]")
ANS = re.compile(r"【答案】|【解析】|【分析】|简析[:：]|答案[:：]|解析[:：]")
SUBQ = re.compile(r"[（(]\s*[1-9]\s*[)）]")
WRITE = re.compile(r"作文|写作|不少于\s*\d+\s*字|题目自拟|文体不限")
LESSON = re.compile(r"教学设计|教学目标|重点、难点|教学重点|教学难点|教学过程|板书设计|新课导入|朗读练习|课时安排")
NUMIN = re.compile(r"(?:^|[\s；;])\(?\d{1,3}\)?\s*[．、\.]")
# 答案区/答题卡特征
ANSKEY = re.compile(r"(?:\b\d{1,3}\s*[.．]\s*[A-Za-z][A-Za-z''\-]{0,18}\s*){4,}")
ABCKEY = re.compile(r"\b\d{1,3}\s*[-—~]\s*\d{1,3}\s*[A-D]{3,}")
BLANKS = re.compile(r"_{5,}")
SCORING = re.compile(r"第[一二三四五]档|得分\s*[:：]|评分标准|内容赋分|总得分\s*[:：]")
HIDE = re.compile(r"[（(]\s*hide\s*[)）]|参考答案|答案与解析|【解析】")
TEACH = re.compile(r"用法|语法讲解|知识点|考点梳理|例题精讲|阅读技巧|解题思路|答题技巧|课时讲解|讲解题型")
PTS = re.compile(r"[（(]\d{1,2}\s*分[)）]")
H4 = re.compile(r"[（(][一二三四五六七八九十][)）]\s*[《【「]")

def is_anskey(s):
    if ANSKEY.search(s) or ABCKEY.search(s) or SCORING.search(s):
        return True
    b = len(BLANKS.findall(s))
    return b >= 5 and b * 8 > max(n(s), 1)

con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
rows = con.execute("""select q.id,q.resource_id,q.seq,q.stem from quality_flags f join questions q on q.id=f.qid
 where f.flag='stem_long' and f.active=1 and q.pickable=1""").fetchall()

plan = []
for qid, rid, seq, stem in rows:
    s = stem or ""
    L = n(s)
    cands = [m.start() for m in H1.finditer(s)] + [m.start() for m in H2.finditer(s)] + [m.start() for m in H4.finditer(s)]
    for m in H3.finditer(s):
        try:
            if int(m.group(1)) > (seq or 0) and m.start() >= L * 0.10:
                cands.append(m.start())
        except Exception:
            pass
    if cands:
        p = min(cands); keep = n(s[:p])
        if keep < 60:
            plan.append((qid, rid, "A_frag_out", keep, L, ""))
        elif is_anskey(s[:p]):
            plan.append((qid, rid, "H_anskey_out", keep, L, ""))
        elif keep < 1200:
            plan.append((qid, rid, "B_cut", keep, L, s[:p]))
        else:
            plan.append((qid, rid, "C_keep", keep, L, ""))
    else:
        if is_anskey(s):
            plan.append((qid, rid, "H_anskey_out", 0, L, ""))
        elif LESSON.search(s) or ANS.search(s) or HIDE.search(s) or TEACH.search(s) or len(PTS.findall(s[:250])) >= 2:
            plan.append((qid, rid, "D_out", 0, L, ""))
        elif WRITE.search(s) or len(SUBQ.findall(s)) >= 3:
            plan.append((qid, rid, "E_ok", 0, L, ""))
        elif len(NUMIN.findall(s)) >= 3:
            plan.append((qid, rid, "F_mix_out", 0, L, ""))
        else:
            plan.append((qid, rid, "G_unknown_ok", 0, L, ""))

from collections import Counter
c = Counter(x[2] for x in plan)
print("总量", len(plan))
for k, v in sorted(c.items()): print(" ", k, v)

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
out = r"E:\jin\netclass\data\export\stemlong_close_%s.csv" % datetime.datetime.now().strftime("%Y%m%d_%H%M")
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["qid", "rid", "action", "keep_len", "stem_len", "head"])
    for x in plan: w.writerow([x[0], x[1], x[2], x[3], x[4], (x[5] or "")[:80].replace("\n", " ")])
print("清单", out)

if APPLY:
    for qid, rid, act, keep, L, cut in plan:
        if act in ("A_frag_out", "D_out", "F_mix_out", "H_anskey_out"):
            con.execute("insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)", (qid, "stem", L, None, now))
            con.execute("update questions set pickable=0 where id=?", (qid,))
            flag, sev = ("ans_paper", 1) if act == "H_anskey_out" else ("relic_stem", 1)
            con.execute("""insert into quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
              values (?,?,?,?,?,?,?,1) on conflict(qid,flag) do update set active=1,sev=excluded.sev,detail=excluded.detail,
              detected_at=excluded.detected_at,source=excluded.source""",
              (qid, rid, flag, sev, "stem_long 收口：残片/多题混排（%s）" % act, now, "stemlong_close"))
            con.execute("update quality_flags set active=0 where qid=? and flag='stem_long'", (qid,))
        elif act == "B_cut":
            con.execute("insert into _warn_bak (qid,field,old_len,old,at) values (?,?,?,?,?)", (qid, "stem", L, None, now))
            con.execute("update questions set stem=? where id=?", (cut.rstrip(), qid))
            con.execute("update quality_flags set active=0 where qid=? and flag='stem_long'", (qid,))
        else:
            con.execute("update quality_flags set active=0 where qid=? and flag='stem_long'", (qid,))
    con.commit()
    q = lambda s: con.execute(s).fetchone()[0]
    print("在池", q("select sum(pickable) from questions"),
          "| 在池带flag", q("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and q.pickable=1"""),
          "| 在池 sev1", q("""select count(*) from quality_flags f join questions q on q.id=f.qid
           where f.active=1 and f.sev=1 and q.pickable=1"""))
con.close()
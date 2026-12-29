# -*- coding: utf-8 -*-
"""D505 E桶：题干/解析尾行混入大题行、栏目标题 -> 规则截尾。
写库前备份 _outside_fix_bak，q_review_log 记 OUTFIX。用法：--dry | --apply
复判在库内重读，不盲信台账截断值。
"""
import sqlite3, csv, os, re, sys, time

ROOT = r"E:\jin\netclass"; EXP = os.path.join(ROOT, "data", "export")
DB = os.path.join(ROOT, "data", "app.db")
LEDGER = os.path.join(EXP, "d505_e_tail_fix_dry.csv")
APPLY = "--apply" in sys.argv

BIGHEAD = re.compile(r"^\s*[一二三四五六七八九十]+、\s*[^\n]{0,20}(填空|计算|解答|选择|实验|探究|应用|连线|综合|作图|专题|证明|判断|阅读|简答|推导|应用题)")
SCORE = re.compile(r"[（(]\s*本题满分\s*\d+\s*分\s*[）)]")
TTYPE = re.compile(r"【\s*题型\s*\d*\s*】|【\s*考点[^】]*】|【\s*知识点[^】]*】")
ANSPT = re.compile(r"^[（(]\s*\d+\s*[）).、]")
FLAT = re.compile(r"\s")
IMG = re.compile(r"【IMG[^】]*】")


def bad_tail(line):
    if not line or ANSPT.match(line):
        return None
    if BIGHEAD.match(line) or SCORE.search(line):
        return "大题行"
    if TTYPE.search(line) and len(line) <= 26:
        return "栏目标题"
    return None


def lines(txt):
    return [l for l in (txt or "").split("\n") if l.strip()]


con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

plan, drop = [], []
rows = list(csv.DictReader(open(LEDGER, encoding="utf-8-sig")))
for r in rows:
    qid = int(r["qid"])
    d = con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not d:
        drop.append((qid, "库内已不存在")); continue
    stem, anl = d["stem"] or "", d["analysis"] or ""
    ans = (d["answer"] or "").strip()
    if not ans:
        drop.append((qid, "无答案")); continue
    sl, al = lines(stem), lines(anl)
    s_hit = bad_tail(sl[-1].strip()) if sl else None
    a_hit = bad_tail(al[-1].strip()) if al else None
    if not (s_hit or a_hit):
        drop.append((qid, "尾行已不符")); continue
    new_stem, new_anl = stem, anl
    note = []
    if a_hit:
        keep = al[:-1]; na = "\n".join(keep)
        if len(FLAT.sub("", na)) < 4:
            drop.append((qid, "analysis截后为空")); continue
        new_anl = na; note.append(f"anl[{a_hit}]")
    if s_hit:
        keep = sl[:-1]; ns = "\n".join(keep)
        plain = IMG.sub("", ns)
        if len(FLAT.sub("", ns)) < 12 or len(re.findall(r"[一-鿿A-Za-z0-9]", plain)) < 8:
            drop.append((qid, "stem截后碎片")); continue
        new_stem = ns; note.append(f"stem[{s_hit}]")
    plan.append((d["id"], d["resource_id"], stem, anl, new_stem, new_anl, ";".join(note)))

print("可修", len(plan), "剔除", len(drop))
for x in drop[:10]:
    print("  drop", x)

if not APPLY:
    for qid, rid, s, a, ns, na, note in plan[:6]:
        print(f"  {qid} {note}")
        print(f"    题尾: {s[-1].strip()[-30:]!r} -> {ns[-1].strip()[-30:]!r}")
    print("\nDRY（未写库）")
    con.close(); sys.exit(0)

con.execute("""CREATE TABLE IF NOT EXISTS _outside_fix_bak(
    qid INTEGER, rid INTEGER, act TEXT, field TEXT, old_val TEXT, at TEXT)""")
now = time.strftime("%Y-%m-%d %H:%M:%S")
n = 0
for qid, rid, stem, anl, new_stem, new_anl, note in plan:
    if new_stem != stem:
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                    (qid, rid, "e_tail", "stem", stem, now))
        con.execute("UPDATE questions SET stem=? WHERE id=?", (new_stem, qid))
    if new_anl != anl:
        con.execute("INSERT INTO _outside_fix_bak VALUES(?,?,?,?,?,?)",
                    (qid, rid, "e_tail", "analysis", anl, now))
        con.execute("UPDATE questions SET analysis=? WHERE id=?", (new_anl, qid))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (qid, rid, "OUTFIX", "e_tail", "截去尾行混入的大题行/栏目标题 " + note, 2, now))
    n += 1
    if n % 200 == 0:
        con.commit(); print("  已修", n)
con.commit()
print("已截尾修复", n)
con.close()

# -*- coding: utf-8 -*-
"""D515 三族死路空壳真坏删除（D510/D511/D512 台账复核收紧）。
删除判据（文本层可自动判，无需人工看图）：
  - D512 全图填空：题干去 IMG 近空(<8字) 且 答案空 且 解析空(<10字)；
  - D510 三角函数塌陷：非 geo_keep，答案空 且 解析空(<10字)；
  - D511 根式定义域：答案空 且 解析空（本轮 0 条）。
保留护栏：geo_keep 正常几何；题干/解析仍完整的大题；有答案文本或解析残文的。
护栏：golden_truth / answers 命中即中止；备份 CSV + _pool_del_bak_full；清九表；OUTDEL 留痕；物理删。
用法 --dry（默认）/ --apply"""
import sqlite3, csv, os, sys, re, datetime, collections

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
REASON = "dead_empty_stem"
IMG = re.compile(r"【IMG:[^】]*】")

REL = {"quality_flags": "qid", "qc_baseline": "qid", "question_fp": "qid",
       "manual_block": "qid", "q_issue_tags": "qid", "q_report": "qid",
       "question_clean_archive": "question_id", "golden_truth": "qid",
       "answers": "question_id"}


def txt(s):
    return re.sub(IMG, "", s or "").strip()


def ans_bad(a):
    # 仅纯空/纯标点占位算空；选项字母 A-D、数字答案均为有效答案，不算坏
    a = (a or "").strip()
    if a == "":
        return True
    return bool(re.fullmatch(r"[．.。\-—_~～\s]+", a))


def load_csv(fn):
    p = os.path.join(EXP, fn)
    if not os.path.exists(p):
        return {}
    return {int(r["id"]): r for r in csv.DictReader(open(p, encoding="utf-8-sig"))}


con = sqlite3.connect(DB if APPLY else "file:%s?mode=ro" % DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")

d510 = load_csv("d510_trig_tier.csv")
d511 = load_csv("d511_rad_domain.csv")
d512 = load_csv("d512_fullimg.csv")

delq, src = [], {}
for qid, r in d512.items():
    d = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not d:
        continue
    if len(txt(d[0])) < 8 and ans_bad(d[1]) and len(txt(d[2])) < 10:
        delq.append(qid); src[qid] = "D512"
for qid, r in d510.items():
    if r["tier"] == "geo_keep":
        continue
    d = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not d:
        continue
    if ans_bad(d[1]) and len(txt(d[2])) < 10:
        delq.append(qid); src[qid] = "D510"
for qid, r in d511.items():
    d = con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?", (qid,)).fetchone()
    if not d:
        continue
    if ans_bad(d[1]) and len(txt(d[2])) < 10:
        delq.append(qid); src[qid] = "D511"

delq = sorted(set(delq))
print("候选删除", len(delq), "分源", dict(collections.Counter(src.values())))

alive = pool = g = a = 0
for i in range(0, len(delq), 900):
    b = delq[i:i+900]; h = ",".join("?" for _ in b)
    alive += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
    pool += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1", b).fetchone()[0]
    g += con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})", b).fetchone()[0]
    a += con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({h})", b).fetchone()[0]
print("现存", alive, "在池", pool, "| golden", g, "answers", a)
if alive != len(delq) or g or a:
    print("中止：护栏不符（golden/answers 有记录或题已缺），未写库"); con.close(); sys.exit(1)

stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak = os.path.join(EXP, f"d515_empty_del_bak_{stamp}.csv")
with open(bak, "w", newline="", encoding="utf-8-sig") as fp:
    w = csv.writer(fp)
    w.writerow(["qid", "rid", "src", "reason", "qtype", "has_answer", "stem", "options", "answer", "analysis", "images"])
    for q in delq:
        d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                           FROM questions WHERE id=?""", (q,)).fetchone()
        if d:
            w.writerow([d[0], d[1], src[q], REASON, d[2], d[3],
                        (d[4] or "").replace("\n", " "), (d[5] or "").replace("\n", " "),
                        (d[6] or "").replace("\n", " "), (d[7] or "").replace("\n", " "),
                        d[8] or ""])
print("备份 CSV", bak)

if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in delq:
    d = con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                       FROM questions WHERE id=?""", (q,)).fetchone()
    if not d:
        continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (d[0], d[1], REASON, d[2], d[3], d[4] or "", d[5] or "", d[6] or "",
                 d[7] or "", d[8] or "", now))
con.commit()

for i in range(0, len(delq), 1000):
    b = delq[i:i+1000]; h = ",".join("?" for _ in b)
    for t, col in REL.items():
        con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})", b)
con.commit()

for q in delq:
    rid = con.execute("SELECT resource_id FROM questions WHERE id=?", (q,)).fetchone()
    rid = rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
                (q, rid, "OUTDEL", "d515_empty_del", f"从严删除/{REASON}/{src[q]}", 2, now))
con.commit()

for i in range(0, len(delq), 1000):
    b = delq[i:i+1000]; h = ",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})", b)
con.commit()

left = 0
for i in range(0, len(delq), 1000):
    b = delq[i:i+1000]; h = ",".join("?" for _ in b)
    left += con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})", b).fetchone()[0]
print("DEL 残留", left)
for t, col in REL.items():
    dang = con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
                       f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang:
        print("  孤儿", t, dang)
q1 = lambda s: con.execute(s).fetchone()[0]
print("剩余总题", q1("SELECT count(*) FROM questions"),
      "| 在池", q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外", q1("SELECT count(*) FROM questions WHERE pickable=0"))
con.close()

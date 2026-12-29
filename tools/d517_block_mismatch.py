# -*- coding: utf-8 -*-
"""D517-A 答案解析错位/多题粘连 3 条已逐条回库复核，备份后 sev1 出池。
DRY=1 只列清单；DRY=0 备份 _d517_bak + qa.save sev1 出池。
不进自动闸：主题脱钩判据误报高，仅对手工复核确认题落标。"""
import sqlite3, os, sys, time, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
DRY = os.environ.get("DRY", "1") == "1"

# (qid, flag, sev, detail)
DECISIONS = [
    (1910536, "ans_anl_mismatch", 1,
     "答案/解析串入抛物线几何题（题干为十全数代数题），同卷干净副本 #2188715 在池，错位重复副本出池"),
    (1910539, "ans_anl_mismatch", 1,
     "选择题配二次函数最优纵横值分段答案与解析，配对副本已出池残缺，错位不可反推，出池"),
    (380519, "stem_next_q", 1,
     "三题粘连（旋转选择+画对称轴+镜面对称文字），答案两段混合、解析空，结构坏不可拆，出池"),
]

if DRY:
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
else:
    con = sqlite3.connect(DB, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

findings = []
os.makedirs(EXP, exist_ok=True)
with open(os.path.join(EXP, "d517_block_mismatch.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "flag", "sev", "answer", "stem_head", "detail"])
    for qid, flag, sev, detail in DECISIONS:
        r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
        if not r:
            print("!! 缺题", qid); continue
        w.writerow([qid, r["resource_id"], flag, sev, (r["answer"] or "")[:50],
                     (r["stem"] or "").replace("\n", " ")[:50], detail])
        findings.append({"qid": qid, "rid": r["resource_id"], "flag": flag, "sev": sev, "detail": detail})
        print("#%d rid=%s %s sev=%d" % (qid, r["resource_id"], flag, sev))
        print("   ans:", repr((r["answer"] or "")[:60]))
        print("   stem:", repr((r["stem"] or "").replace("\n", " ")[:70]))

if DRY:
    con.close(); sys.exit(0)

ts = time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d517_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
for qid, flag, sev, detail in DECISIONS:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    con.execute("INSERT INTO _d517_bak VALUES(?,?,?,?,?,?,?)",
                (qid, r["resource_id"], r["stem"], r["answer"], r["analysis"], flag, ts))
qa.save(con, findings, source="d517")
con.commit()
con.close()
print("已备份并出池:", len(findings))

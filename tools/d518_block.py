# -*- coding: utf-8 -*-
"""D518 复核确认硬坏题备份后 sev1 出池。DRY=1 清单；DRY=0 备份 _d518_bak + qa.save。"""
import sqlite3, os, sys, time, csv
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import qa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
DRY = os.environ.get("DRY", "1") == "1"

# (qid, flag, sev, detail)
DECISIONS = [
    (2194487, "ans_anl_mismatch", 1,
     "分式化简题干(a=3+√2)，答案为页脚残文「页」，解析整道串入反比例双曲线坐标题，错位不可反推；同卷正本 #2194489 在池配对完整，错位重复副本出池"),
    (2194486, "ans_anl_mismatch", 1,
     "双曲线求 k 题干，答案为「>」，解析整道串入无理数平方比大小题，题干-解析主题脱钩，错位不可反推，出池"),
    (2194488, "ans_anl_mismatch", 1,
     "二次函数新定义题干，答案残文「96 4 页」，解析整道串入正方形折叠题，错位不可反推；正本解析 #2194490 在池，错位副本出池"),
    (2194483, "ans_anl_mismatch", 1,
     "非负实数不等式题干，解析整道串入车票树状图概率题，题干-解析主题脱钩，错位不可反推，出池"),
    (2194126, "ans_anl_mismatch", 1,
     "无理数选择题题干，答案为数字 3，解析整道复制几何概率地板砖题，错位不可反推；正本 #2194121 在池配对，错位副本出池"),
]

if DRY:
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
else:
    con = sqlite3.connect(DB, timeout=120)
    con.execute("PRAGMA busy_timeout=300000")
con.row_factory = sqlite3.Row

findings = []
os.makedirs(EXP, exist_ok=True)
with open(os.path.join(EXP, "d518_block.csv"), "w", newline="", encoding="utf-8-sig") as f:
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
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
for qid, flag, sev, detail in DECISIONS:
    r = con.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (qid, r["resource_id"], r["stem"], r["answer"], r["analysis"], flag, ts))
qa.save(con, findings, source="d518")
con.commit()
con.close()
print("已备份并出池:", len(findings))

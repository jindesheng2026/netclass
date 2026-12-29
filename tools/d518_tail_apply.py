# -*- coding: utf-8 -*-
import sqlite3, os, re, csv, sys, time, datetime
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
DRY = os.environ.get("DRY", "1") == "1"

RELIC_RX = [
    re.compile(u"用橡皮擦干净|橡皮擦干净后|再选涂其他答案|选涂其它答案|答案标号"),
    re.compile(u"写在本试卷上无效|答在试卷上无效|本试卷上无效"),
    re.compile(u"2B铅笔|2B 铅笔|铅笔作答|加黑加粗|涂黑填涂"),
    re.compile(u"答题卡上对应题|答题卡上对应|答题卡及本试卷|监考教师|准考证号|考场号|座位号"),
    re.compile(u"年中考(?:第?[一二三四五六七八九十]+次)?模拟考试[（(].{2,8}卷[）)]"),
    re.compile(u"学校\s*[:：]?\s*班级\s*[:：]?\s*姓名\s*[:：]?\s*考号|姓名\s*考号|装订线|密封线|密.*封.*线"),
    re.compile(u"选择题每小题选出答案后|用黑色字迹|黑色签字笔|黑色墨水"),
]
BODY_VERB = re.compile(u"答题卡上画|答题卡上作|答题卡上连线|在答题卡上涂|答题卡上按题意")
IMG = re.compile(u"【IMG:[^】]+】")
NEXTQ = re.compile(u"\d{1,2}[\.．、]\s*[（(]?20\d{2}|\d{1,2}[\.．、]\s*[\u4e00-\u9fa5]{5,}")
def is_relic(line):
    if not line or BODY_VERB.search(line): return False
    return any(rx.search(line) for rx in RELIC_RX)

if DRY:
    con = sqlite3.connect("file:"+DB+"?mode=ro", uri=True)
else:
    con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows = con.execute("SELECT id,resource_id,stem,answer,analysis,pickable FROM questions WHERE pickable=1").fetchall()
plan, risky = [], []
for r in rows:
    stem = r["stem"] or ""
    lines = [x.rstrip() for x in stem.split("\n")]
    if len(lines) < 3: continue
    n = 0
    while n < len(lines) and is_relic(lines[-1-n].strip()): n += 1
    if n == 0: continue
    kept = "\n".join(lines[:len(lines)-n]).rstrip()
    relic = "\n".join(lines[len(lines)-n:])
    core = re.sub(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|√_]","", kept)
    if len(core) < 20 or IMG.search(relic) or NEXTQ.search(relic):
        risky.append((r["id"], relic[:30])); continue
    plan.append((r["id"], r["resource_id"], stem, kept, relic))

print("计划截尾:", len(plan), " 留档:", len(risky))
out = os.path.join(ROOT, "data", "export", "d518_tail_apply.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(fh); w.writerow([u"题ID",u"卷ID",u"截前",u"截后",u"残文"])
    for x in plan: w.writerow([x[0],x[1],x[2].replace("\n"," | "),x[3].replace("\n"," | "),x[4].replace("\n"," | ")])

if DRY:
    for x in plan[:15]:
        print("\n#%d rid=%s\n  前: %s\n  后: %s\n  残: %s" % (x[0],x[1],x[2][:70],x[3][:70],x[4][:50]))
else:
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    for qid, rid, old, new, relic in plan:
        con.execute("UPDATE questions SET stem=? WHERE id=?", (new, qid))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
                       VALUES(?,?,?,?,?,?,?,1)
                       ON CONFLICT(qid,flag) DO UPDATE SET active=1,detail=excluded.detail,detected_at=excluded.detected_at""",
                    (qid, rid, "tail_relic_clean", 2, "尾部卷头/答题卡/装订线残文截除: " + relic[:40], ts, "d518"))
    con.commit()
    print("已写库截尾:", len(plan))
con.close()

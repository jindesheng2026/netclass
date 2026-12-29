# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row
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
NEXTQ = re.compile(u"(?:^|\s)\d{1,2}[\.．、]\s*(?:20\d{2}|（\d{4}|[A-Za-z\u4e00-\u9fa5]{4,})")
def is_relic(line):
    if not line or BODY_VERB.search(line): return False
    return any(rx.search(line) for rx in RELIC_RX)

A, B, C = [], [], []
rows = con.execute("SELECT id,resource_id,seq,stem,answer,pickable FROM questions WHERE pickable=1").fetchall()
for r in rows:
    stem = r["stem"] or ""
    lines = [x.rstrip() for x in stem.split("\n")]
    if len(lines) < 3: continue
    n = 0
    while n < len(lines) and is_relic(lines[-1-n].strip()): n += 1
    if n == 0: continue
    kept = "\n".join(lines[:len(lines)-n])
    relic = "\n".join(lines[len(lines)-n:])
    core = re.sub(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|√]","", kept)
    if len(core) < 12: continue
    if IMG.search(relic):
        B.append((r["id"], r["resource_id"], n, kept[:50], relic[:60]))
    elif NEXTQ.search(relic):
        C.append((r["id"], r["resource_id"], n, kept[:50], relic[:60]))
    else:
        A.append((r["id"], r["resource_id"], n, kept[:50], relic[:60]))

print("A 纯文字可截:", len(A))
print("B 残文行挂IMG(图需保留):", len(B))
print("C 行内混下一题题号(留档):", len(C))
for tag, arr in [("A",A),("B",B),("C",C)]:
    print("\n== %s ==" % tag)
    for x in arr[:12]:
        print("  #%d rid=%s 截%d | 干:%s | 残:%s" % (x[0],x[1],x[2],x[3],x[4]))
# 查目标题
t = con.execute("SELECT id,stem FROM questions WHERE id=1896327").fetchone()
if t:
    lines=[x for x in t["stem"].split("\n")]
    print("\n#1896327 行数", len(lines), "尾3行:")
    for L in lines[-3:]: print("   ", repr(L[:60]))
con.close()

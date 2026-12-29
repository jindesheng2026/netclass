# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
ROOT = r"E:\jin\netclass"
con = sqlite3.connect(r"file:" + os.path.join(ROOT, "data", "app.db") + "?mode=ro", uri=True)
con.row_factory = sqlite3.Row

# 残文说明行（整行是卷头/答题卡/装订线/姓名考号说明，不含本题问句）
RELIC_RX = [
    re.compile(u"用橡皮擦干净|橡皮擦干净后|再选涂其他答案|选涂其它答案|答案标号"),
    re.compile(u"写在本试卷上无效|答在试卷上无效|本试卷上无效"),
    re.compile(u"2B铅笔|2B 铅笔|铅笔作答|加黑加粗|涂黑填涂"),
    re.compile(u"答题卡上对应题|答题卡上对应|答题卡及本试卷|监考教师|准考证号|考场号|座位号"),
    re.compile(u"年中考(?:第?[一二三四五六七八九十]+次)?模拟考试[（(].{2,8}卷[）)]"),
    re.compile(u"学校\s*[:：]?\s*班级\s*[:：]?\s*姓名\s*[:：]?\s*考号|姓名\s*考号|装订线|密封线|密.*封.*线"),
    re.compile(u"选择题每小题选出答案后|用黑色字迹|黑色签字笔|黑色墨水"),
]
# 正文合法动词（题干本来就让在答题卡上操作，不截）
BODY_VERB = re.compile(u"答题卡上画|答题卡上作|答题卡上连线|在答题卡上涂|答题卡上按题意")

def is_relic(line):
    if not line:
        return False
    if BODY_VERB.search(line):
        return False
    return any(rx.search(line) for rx in RELIC_RX)

rows = con.execute("""SELECT id,resource_id,seq,qtype,stem,answer,analysis,pickable
                      FROM questions WHERE pickable=1""").fetchall()
hits = []
for r in rows:
    stem = r["stem"] or ""
    lines = [x.rstrip() for x in stem.split("\n")]
    if len(lines) < 3:
        continue
    # 从尾部连续数残文行
    n = 0
    while n < len(lines) and is_relic(lines[-1-n].strip()):
        n += 1
    if n == 0:
        continue
    kept = "\n".join(lines[:len(lines)-n])
    kept_core = re.sub(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|√]","", kept)
    if len(kept_core) < 12:
        continue
    hits.append((r["id"], r["resource_id"], r["qtype"], n,
                 kept.replace("\n"," ")[:60],
                 "\n".join(lines[len(lines)-n:]).replace("\n"," | "),
                 (r["answer"] or "").replace("\n"," ")[:24]))

print("可截尾候选:", len(hits))
out = os.path.join(ROOT, "data", "export", "d518_tail_clean.csv")
with open(out, "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow([u"题ID", u"卷ID", u"题型", u"截残行数", u"截后题干", u"被截残文", u"答案"])
    for x in hits:
        w.writerow(x)
for x in hits[:25]:
    print("  #%d rid=%s 截%d行 | 干:%s | 残:%s" % (x[0], x[1], x[3], x[4], x[5][:50]))
con.close()

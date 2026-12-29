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
# 残文行内混下一题题号：12. 或 12． 后跟 (2021 / 地名 / 长中文
NEXTQ = re.compile(u"\d{1,2}[\.．、]\s*[（(]?20\d{2}|\d{1,2}[\.．、]\s*[\u4e00-\u9fa5]{5,}")
def is_relic(line):
    if not line or BODY_VERB.search(line): return False
    return any(rx.search(line) for rx in RELIC_RX)

clean, risky = [], []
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
    core = re.sub(r"[\s（）()【】\[\]，,、；;：:．.。·\-—_/＝=+＋×÷°%＃#\"'？?！!～~|√_]","", kept)
    if len(core) < 20:  # 主体过短/纯填空线，留档
        risky.append((r["id"],"主体过短",kept[:40],relic[:40])); continue
    if IMG.search(relic):  # 图挂残文行，先留档人工核
        risky.append((r["id"],"残文挂IMG",kept[:40],relic[:40])); continue
    if NEXTQ.search(relic):  # 混下一题
        risky.append((r["id"],"混下一题",kept[:40],relic[:40])); continue
    clean.append((r["id"], r["resource_id"], n, kept, relic))

print("可截 A:", len(clean), " 留档 risky:", len(risky))
out = os.path.join(ROOT, "data", "export", "d518_tail_clean_final.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as fh:
    w=csv.writer(fh); w.writerow([u"题ID",u"卷ID",u"截行数",u"截后题干",u"残文"])
    for x in clean: w.writerow([x[0],x[1],x[2],x[3],x[4]])
print("\nrisky 分布:")
from collections import Counter
c=Counter(x[1] for x in risky)
for k,v in c.items(): print("  ",k,v)
for x in risky[:15]:
    print("  #%d [%s] 干:%s 残:%s" % (x[0],x[1],x[2],x[3]))
con.close()

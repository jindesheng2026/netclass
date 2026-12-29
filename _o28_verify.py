import sqlite3, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import qa
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
# 1) 复扫：行尾「＝ 答案」形态（fill 池内）
UNIT = r"(?:°|度|cm|mm|km|m|元|人|个|天|小时|分钟|千克|克|吨|米|倍|%|％)"
resid = []
for qid, ans, stem in cur.execute("select id,answer,stem from questions where pickable=1 and has_answer=1 and qtype='fill'"):
    num = re.match(r"^([0-9]+(?:\.[0-9]+)?)", (ans or "").strip())
    if not num:
        continue
    if re.search(r"＝\s*" + re.escape(num.group(1)) + r"\s*" + UNIT + r"?\s*[．。\.]?\s*$", stem, re.M):
        resid.append(qid)
print("resid after fix (crude):", len(resid))
# 2) 质检 108 条
ids = [r[0] for r in cur.execute("select id from _o26_bak").fetchall()]
flags = []
for qid in ids:
    row = cur.execute("select * from questions where id=?", (qid,)).fetchone()
    chk = qa.check_q(dict(row))
    if chk:
        flags.append((qid, chk))
print("qc flags on fixed set:", len(flags))
for f in flags[:8]:
    print(" ", f[0], f[1][:3])
# 3) 基准
print("pool", cur.execute("select count(*) from questions where pickable=1").fetchone()[0],
      "all", cur.execute("select count(*) from questions").fetchone()[0],
      "manual_block", cur.execute("select count(*) from manual_block").fetchone()[0])

import os, sys, re, json, sqlite3, datetime
os.chdir(r"E:\jin\netclass")
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
c.execute("PRAGMA journal_mode=WAL")
ids = [1837247, 1837248, 1837249, 1875098, 1875101, 2078882]
def norm(s):
    return re.sub(r"[\s　]", "", re.sub(r"【\s*(分析|详解|解答|点评|点睛|考点)\s*】", "", s or ""))
bak, done = [], 0
for qid in ids:
    a = c.execute("SELECT analysis FROM questions WHERE id=?", (qid,)).fetchone()["analysis"] or ""
    m = re.search(r"【\s*(分析|详解|解答|点评|点睛|考点)\s*】", a)
    if not m:
        print("#%s 无标签，跳过" % qid); continue
    head, tail = a[:m.start()], a[m.start():]
    h, t = norm(head), norm(tail)
    if h and len(h) >= 30 and t.startswith(h[:40]):
        bak.append({"id": qid, "analysis": a})
        c.execute("UPDATE questions SET analysis=? WHERE id=?", (tail.strip(), qid))
        done += 1
        print("#%s 去掉重复前缀 %d 字 → 剩 %d 字" % (qid, len(head), len(tail.strip())))
    else:
        print("#%s 前缀非完全重复，未动 | head[:30]=%r tail[:30]=%r" % (qid, h[:30], t[:30]))
c.commit()
if bak:
    p = r"data/backup/解析重复去重_%s.json" % datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    json.dump(bak, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    print("已改 %d 题，备份 %s" % (done, p))

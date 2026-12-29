"""① 尾悬空括号补全；② 复核「答案误抓题干」标记。"""
import sqlite3, csv, sys, datetime

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"
APPLY = "--apply" in sys.argv

c = sqlite3.connect(DB)
rows = c.execute("select id, stem, qtype, options, pickable from questions").fetchall()

tail = []
for qid, s, qt, o, pk in rows:
    if not s:
        continue
    t = s.rstrip()
    if t.endswith(("（", "(")):
        tail.append((qid, s, t[:-1].rstrip() + "（ ）", qt, pk))

ans_ok, ans_empty = [], []
for qid, s, a, pk in c.execute("""select id, stem, answer, pickable from questions
  where cond_reason='答案误抓题干，已清空待补'"""):
    (ans_ok if (a or "").strip() else ans_empty).append((qid, s, a, pk))

print("尾括号待补 %d（其中 choice %d，可进卷 %d）"
      % (len(tail), sum(1 for x in tail if x[3] == "choice"), sum(1 for x in tail if x[4] == 1)))
print("答案标记 %d 条：answer 有内容 %d，answer 为空 %d"
      % (len(ans_ok) + len(ans_empty), len(ans_ok), len(ans_empty)))
for x in tail[:3]:
    print("  尾 #%s |%s|" % (x[0], x[2][-50:].replace("\n", " / ")))
for x in ans_empty[:3]:
    print("  空答案 #%s |%s|" % (x[0], (x[1] or "")[:60].replace("\n", " / ")))

if not APPLY:
    print("\n[dry-run]")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for qid, old, new, qt, pk in tail:
    c.execute("update questions set stem=? where id=?", (new, qid))
    log.append([qid, "尾括号补全", old, new, pk, ts])
for qid, s, a, pk in ans_ok:
    c.execute("update questions set cond_reason=NULL where id=?", (qid,))
    log.append([qid, "复核答案标记-有答案恢复", s, s, pk, ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("\n已写库 %d 条（尾括号 %d + 恢复 %d）" % (len(log), len(tail), len(ans_ok)))

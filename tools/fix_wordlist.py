"""判废「词汇表/讲义混入题干」：句子+生词注释、整本词表、答案+考点表。"""
import sqlite3, re, csv, sys, datetime

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\题库体检_修复留档.csv"
APPLY = "--apply" in sys.argv

TRIPLE = re.compile(r"[A-Za-z]{2,18}\s*(?:n|v|vt|vi|a|adj|adv)\.\s*(?:&|and)?\s*[\u4e00-\u9fa5；;，,/]")
IPA = re.compile(r"\[[^\]\n]{0,26}[ˈˌəɪʊæɑɔɜθðʃʒŋːɒʌ][^\]\n]{0,26}\]")
HEAD = ("词性&释义", "原形 |", "词性/释义", "单词呈现", "词形转换")

c = sqlite3.connect(DB)
rows = c.execute("""select q.id, q.stem, q.pickable, q.cond_reason, r.subject from questions q
  left join resources r on r.id=q.resource_id""").fetchall()

hit = []
for qid, s, pk, cr, subj in rows:
    if not s or len(s) < 60:
        continue
    t = len(TRIPLE.findall(s))
    ipa = len(IPA.findall(s))
    hd = any(h in s for h in HEAD)
    if t >= 10 or ipa >= 5 or (hd and t >= 3):
        hit.append((qid, s, pk, cr))

print("命中 %d 题，其中当前可进卷 %d" % (len(hit), sum(1 for h in hit if h[2] == 1)))
if not APPLY:
    print("[dry-run]")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for qid, s, pk, cr in hit:
    if pk != 1:
        continue
    c.execute("update questions set pickable=0, cond_reason='词汇表/讲义混入' where id=?", (qid,))
    log.append([qid, "词汇表/讲义混入", s[:4000], "", pk, ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已判废 %d 条" % len(log))

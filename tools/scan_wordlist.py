"""词汇表/讲义混入判定：三条判据合并，输出待判废名单。"""
import sqlite3, re, csv

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\词汇表_待判废.csv"

TRIPLE = re.compile(r"[A-Za-z]{2,18}\s*(?:n|v|vt|vi|a|adj|adv)\.\s*(?:&|and)?\s*[\u4e00-\u9fa5；;，,/]")
IPA = re.compile(r"\[[^\]\n]{0,26}[ˈˌəɪʊæɑɔɜθðʃʒŋːɒʌ][^\]\n]{0,26}\]")
HEAD = ("词性&释义", "原形 |", "词性/释义", "单词呈现", "词形转换")

c = sqlite3.connect(DB)
rows = c.execute("""select q.id, q.stem, q.pickable, r.subject from questions q
  left join resources r on r.id=q.resource_id""").fetchall()

cand = []
for qid, s, pk, subj in rows:
    if not s or len(s) < 60:
        continue
    t = len(TRIPLE.findall(s))
    ipa = len(IPA.findall(s))
    hd = any(h in s for h in HEAD)
    if t >= 10 or ipa >= 5 or (hd and t >= 3):
        cand.append((qid, t, ipa, hd, pk, len(s), subj or "", s))

print("候选 %d 题（t≥10 / 音标≥5 / 表头+三元组≥3）" % len(cand))
print("  其中当前可进卷(pickable=1)：%d" % sum(1 for x in cand if x[4] == 1))
print()
for x in cand:
    print("#%s t=%d ipa=%d hd=%s pk=%s %d字 %s |%s|"
          % (x[0], x[1], x[2], int(x[3]), x[4], x[5], x[6], x[7][:70].replace("\n", " / ")))

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["题号", "三元组", "音标", "表头", "pickable", "字数", "学科", "题干前160"])
    for x in cand:
        w.writerow([x[0], x[1], x[2], int(x[3]), x[4], x[5], x[6], x[7][:160].replace("\n", " / ")])

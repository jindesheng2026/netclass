"""建立人工判废名单表 manual_block，并把词汇表类 87 题写入。"""
import sqlite3, re, datetime

DB = r"E:\jin\netclass\data\app.db"
TRIPLE = re.compile(r"[A-Za-z]{2,18}\s*(?:n|v|vt|vi|a|adj|adv)\.\s*(?:&|and)?\s*[\u4e00-\u9fa5；;，,/]")
IPA = re.compile(r"\[[^\]\n]{0,26}[ˈˌəɪʊæɑɔɜθðʃʒŋːɒʌ][^\]\n]{0,26}\]")
HEAD = ("词性&释义", "原形 |", "词性/释义", "单词呈现", "词形转换")

c = sqlite3.connect(DB)
c.execute("CREATE TABLE IF NOT EXISTS manual_block(qid INTEGER PRIMARY KEY, reason TEXT, ts TEXT)")
rows = c.execute("""select q.id, q.stem from questions q left join resources r on r.id=q.resource_id""").fetchall()
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
n = 0
for qid, s in rows:
    if not s or len(s) < 60:
        continue
    t = len(TRIPLE.findall(s)); ipa = len(IPA.findall(s)); hd = any(h in s for h in HEAD)
    if t >= 10 or ipa >= 5 or (hd and t >= 3):
        c.execute("INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,?)", (qid, "词汇表/讲义混入", ts))
        n += 1
c.commit()
print("manual_block 写入 %d 条，表内共 %d" % (n, c.execute("select count(*) from manual_block").fetchone()[0]))

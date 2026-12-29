import csv, sqlite3, sys, random, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=list(csv.reader(open(r"E:\jin\netclass\data\backup\_txtbad_pc_20261206.csv",encoding="utf-8-sig")))[1:]
BLEED=("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛")
random.seed(7)
def dump(subj, flag, n=5):
    ids=[int(q) for s,f,q in rows if s==subj and flag in f]
    print("==", subj, flag, len(ids))
    for qid in random.sample(ids, min(n,len(ids))):
        r=con.execute("select stem,options from questions where id=?", (qid,)).fetchone()
        o=json.loads(r["options"])
        mark = "含解析标记" if any(b in " ".join(o) for b in BLEED) else "仅长度超限"
        print("  #%s [%s] %s" % (qid, mark, (r["stem"] or "")[:50].replace("\n"," ")))
        for x in o: print("      -", str(x)[:70])
dump("物理","选项粘连解析")
dump("化学","运算符缺项")

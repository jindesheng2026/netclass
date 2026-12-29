import csv, sqlite3, json, collections, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
rows=list(csv.reader(open(r"E:\jin\netclass\data\export\数学文本体检_20261206.csv",encoding="utf-8-sig")))[1:]
by=collections.defaultdict(list)
for qid,f in rows:
    for x in f.split("|"): by[x].append(int(qid))
for k,v in sorted(by.items(), key=lambda x:-len(x[1])): print(k, len(v))
print()
# 选项数分布
cnt=collections.Counter()
ids=by["选项数异常"][:20000]
for i in range(0,len(ids),1):
    r=con.execute("select options from questions where id=?", (ids[i],)).fetchone()
    try: o=json.loads(r["options"]) if r["options"] else []
    except Exception: o=[]
    cnt[len(o)]+=1
print("选项数分布(取样):", dict(cnt))
print()
import random
random.seed(1)
def show(flag, n=4):
    print("==", flag)
    for qid in random.sample(by[flag], min(n,len(by[flag]))):
        r=con.execute("select id,qtype,stem,options from questions where id=?", (qid,)).fetchone()
        print(" #%s %s | %s" % (r["id"], r["qtype"], (r["stem"] or "").replace("\n"," / ")[:90]))
        print("    opts:", (r["options"] or "")[:120])
for f in ("运算符缺项","无根号","空括号连排","选项粘连","行尾残字"):
    show(f)

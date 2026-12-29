import sqlite3, json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
hits=[]
for r in con.execute("""select q.id,q.stem,q.options from questions q join resources r on q.resource_id=r.id
        where r.subject='数学' and q.pickable=1"""):
    st=r["stem"] or ""; fl=[]
    if re.search(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)', st): fl.append("题干混解析")
    try: o=[str(x) for x in json.loads(r["options"])] if r["options"] else []
    except Exception: o=[]
    if len(o)>=4 and len(set(x.strip() for x in o))<len(o): fl.append("选项重复")
    if fl: hits.append((r["id"], "|".join(fl)))
print("补充命中:", len(hits))
con.executemany("update questions set txt_bad=1, txt_reason=coalesce(txt_reason||'+','')||?, pickable=0 where id=?", hits)
con.commit()
print("txt_bad 合计:", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
print("数学可组卷:", con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
   where r.subject='数学' and q.pickable=1""").fetchone()[0])
print("全库可组卷:", con.execute("select count(*) from questions where pickable=1").fetchone()[0])
import csv
with open(r"E:\jin\netclass\data\backup\_txtbad2_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","flags"]); w.writerows(hits)

# -*- coding: utf-8 -*-
# D519-B 跨rid重复副本去重：DRY=1 复算清单；DRY=0 备份 _d518_bak + qa.save 出池
import sqlite3, os, sys, re, collections, csv, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
DRY=os.environ.get("DRY","1")=="1"
IMG=re.compile(r'【IMG:([^】]+)】')

if DRY:
    con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
else:
    con=sqlite3.connect(DB,timeout=120); con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,images FROM questions WHERE pickable=1").fetchall()
groups=collections.defaultdict(list)
for r in rows:
    st=r["stem"] or ""; op=r["options"] or ""
    if len(qa._flat(st))<12: continue
    imgs=tuple(sorted(set(IMG.findall(st)+IMG.findall(op))))
    groups[(qa._flat(st), qa._flat(op), imgs)].append(r)
cross={k:v for k,v in groups.items() if len({x["resource_id"] for x in v})>=2}

def an(x): return qa._nz(x["answer"] or "")
def score(x): return (1 if an(x) else 0, len(qa._flat(x["analysis"] or "")),
                      1 if (x["options"] or "").strip() not in ("","[]") else 0)

bad=set(r[0] for r in con.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag<>?",("issue_r12_dup",)))
drop=[]; hold_loss=0; hold_bad=0; hold_conflict=0
for k,v in cross.items():
    ans={an(x) for x in v if an(x)}
    if len(ans)>=2:
        hold_conflict+=len(v); continue
    v.sort(key=score,reverse=True); keep=v[0]
    if keep["id"] in bad:
        hold_bad+=len(v); continue
    loss=any((an(x) and not an(keep)) or (len(qa._flat(x["analysis"] or ""))>0 and len(qa._flat(keep["analysis"] or ""))==0) for x in v[1:])
    if loss:
        hold_loss+=len(v); continue
    for x in v[1:]:
        drop.append((x["id"],x["resource_id"],keep["id"]))

print("出池副本:",len(drop))
print("留档-信息损失组副本:",hold_loss," 留档-主条坏标组副本:",hold_bad," 留档-答案冲突副本:",hold_conflict)

os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d519b_drop_final.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","keep_qid"]); w.writerows(drop)

if DRY:
    con.close(); sys.exit(0)

ts=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
findings=[]
for qid,rid,keep in drop:
    r=con.execute("SELECT * FROM questions WHERE id=?",(qid,)).fetchone()
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (qid,rid,r["stem"],r["answer"],r["analysis"],"issue_r12_dup",ts))
    findings.append({"qid":qid,"rid":rid,"flag":"issue_r12_dup","sev":1,
                      "detail":"跨rid重复副本（与他卷同题逐字相同，保留主条 #%d）"%keep})
qa.save(con,findings,source="d519b")
con.commit(); con.close()
print("已备份并出池:",len(findings))

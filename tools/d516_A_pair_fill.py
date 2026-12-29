# -*- coding: utf-8 -*-
"""D516 A_PAIR_PARSE 同源教师版回填（answer/analysis/has_answer）。
只回填教师版按题干前16字对齐命中、且解析段非空的题；未命中/解析空/配对失败记入 nofill 清单供删除追加。
护栏：golden/豁免/answers 绑定题不回填（转人工）。不动 stem/options/images。
用法: python tools/d516_A_pair_fill.py dry [批次卷数]
      python tools/d516_A_pair_fill.py apply
"""
import os, sys, re, csv, io, json, sqlite3, threading, collections, datetime
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT); os.chdir(ROOT)
DB=os.path.join(ROOT,"data","app.db")
import db, parser, textkit
TMP=os.path.join(ROOT,"data","_pair_tmp_d516A")
EXP=os.path.join(ROOT,"data","export")
EXEMPT={1203066,1202862,1048129,143400,807060}
PAIRS=(('（学生版）','（教师版）'),('(学生版)','(教师版)'),('学生版','教师版'),
       ('（原卷版）','（解析版）'),('(原卷版)','(解析版)'),('原卷版','解析版'))
def partner(path):
    d,fn=os.path.split(path)
    if not os.path.isdir(d): return None
    files=os.listdir(d)
    for a,b in PAIRS:
        if a not in fn: continue
        cand=fn.replace(a,b)
        if cand in files: return os.path.join(d,cand)
        key=re.sub(r'[\s_（）()]','',cand)
        for f in files:
            if re.sub(r'[\s_（）()]','',f)==key: return os.path.join(d,f)
    return None
def key_of(stem):
    s=re.sub(r'【IMG[^】]*】','',stem or ''); s=re.sub(r'\s+','',s)
    return s[:16] if len(s)>=16 else s
def parse_doc(path,rid,tag):
    media=os.path.join(TMP,str(rid)+tag); os.makedirs(media,exist_ok=True)
    try:
        lines,_=textkit.extract_text_lines(path,media,'p%s%s'%(rid,tag))
        textkit.convert_wmf_to_png(media)
        qs=parser.try_multi_set(lines,subject='数学')
        if qs is None: qs=parser.parse_lines(lines,subject='数学')
        return qs or []
    except Exception: return []
KEY=["解：","解析：","解析:","【详解】","详解】","证明：","故选","思路","点拨"]

mode=sys.argv[1] if len(sys.argv)>1 else "dry"
lim=int(sys.argv[2]) if len(sys.argv)>2 else 0
rows=list(csv.DictReader(open(os.path.join(EXP,"_d516_回源分层_20261218.csv"),encoding="utf-8-sig")))
A=[x for x in rows if x["bucket"]=="A_PAIR_PARSE"]
rid_q=collections.defaultdict(list)
for x in A: rid_q[int(x["rid"])].append(int(x["qid"]))
rid_list=sorted(rid_q)
if lim: rid_list=rid_list[:lim]
print("模式",mode,"卷",len(rid_list),"题",sum(len(rid_q[r]) for r in rid_list))

con=sqlite3.connect(DB if mode=="apply" else "file:%s?mode=ro"%DB,uri=mode!="apply",timeout=180)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
# 护栏集合
golden=set(); ans=set()
for i in range(0,len(A),900):
    b=[int(x["qid"]) for x in A][i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({h})",b): golden.add(r["qid"])
    for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b): ans.add(r["question_id"])

fill=[]; nofill=[]; guard=[]; stats=collections.Counter()
for ri,rid in enumerate(rid_list):
    qids=rid_q[rid]
    d=con.execute("SELECT path FROM resources WHERE id=?",(rid,)).fetchone()
    if not d: stats["nores"]+=len(qids); continue
    p=partner(d["path"])
    if not p:
        stats["nopartner"]+=len(qids); nofill+=[(q,"nopartner") for q in qids]; continue
    box={}
    def work():
        try: box["t"]=parse_doc(p,rid,"t")
        except Exception as e: box["e"]=e
    th=threading.Thread(target=work,daemon=True); th.start(); th.join(12)
    if "e" in box or "t" not in box:
        stats["parsefail"]+=len(qids); nofill+=[(q,"parsefail") for q in qids]; continue
    tqs=box["t"]
    if len(tqs)<3:
        stats["fewq"]+=len(qids); nofill+=[(q,"fewq") for q in qids]; continue
    used=set()
    for qid in qids:
        if qid in golden or qid in EXEMPT or qid in ans:
            guard.append(qid); continue
        q=con.execute("SELECT stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
        if not q: continue
        k=key_of(q["stem"])
        if len(k)<8: stats["keylow"]+=1; nofill.append((qid,"keylow")); continue
        hit=None
        for i,t in enumerate(tqs):
            if i in used: continue
            if key_of(t.get("stem"))[:len(k)]==k: hit=i; break
        if hit is None:
            stats["nomatch"]+=1; nofill.append((qid,"nomatch")); continue
        used.add(hit); t=tqs[hit]
        ana=(t.get("analysis") or "").strip(); ans_t=(t.get("answer") or "").strip()
        if not ana and not ans_t:
            stats["empty"]+=1; nofill.append((qid,"empty")); continue
        if not ana:
            stats["noana"]+=1; nofill.append((qid,"noana")); continue
        has_key=any(x in ana for x in KEY)
        stats["fill"]+=1; stats["ana"]+=1
        if has_key: stats["key"]+=1
        fill.append(dict(qid=qid,rid=rid,ans=ans_t,ana=ana,key=int(has_key)))
    if (ri+1)%100==0: print("  进度",ri+1,"/",len(rid_list),dict(stats),flush=True)

print("统计",dict(stats),"| 护栏",len(guard))
# dry 导出候选 + nofill
cf=os.path.join(EXP,"_d516_A回填候选_dry.csv")
with open(cf,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["qid","rid","ans","ana","key"]); w.writeheader(); w.writerows(fill)
cn=os.path.join(EXP,"_d516_A_nofill.csv")
with open(cn,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","why"]); w.writerows(nofill)
print("回填候选",len(fill),"| 含讲解标志",sum(1 for x in fill if x["key"]),"| nofill",len(nofill))

if mode!="apply":
    print("DRY（未写库）"); import shutil; shutil.rmtree(TMP,ignore_errors=True); con.close(); sys.exit(0)

# apply：备份原值 → 写库
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
bak=[]
for x in fill:
    cur=con.execute("SELECT answer,analysis,has_answer FROM questions WHERE id=?",(x["qid"],)).fetchone()
    if cur: bak.append({"id":x["qid"],"answer":cur["answer"],"analysis":cur["analysis"],"has_answer":cur["has_answer"]})
json.dump(bak,open(os.path.join(ROOT,"data","_d516_A_pair_bak.json"),"w",encoding="utf-8"),ensure_ascii=False)
n=0; na=0
for x in fill:
    ana=x["ana"]
    if not ana: continue
    con.execute("UPDATE questions SET analysis=?,has_answer=1 WHERE id=?",(ana,x["qid"]))
    n+=1; na+=1
con.commit()
print("写库",n,"题，带解析",na,"；仅补 analysis，answer 原值保留；备份 data/_d516_A_pair_bak.json")
# 回归
q1=lambda s: con.execute(s).fetchone()[0]
print("剩余总题",q1("SELECT count(*) FROM questions"),"| 在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| golden",q1("SELECT count(*) FROM golden_truth"),"| answers",q1("SELECT count(*) FROM answers"))
import shutil; shutil.rmtree(TMP,ignore_errors=True); con.close()

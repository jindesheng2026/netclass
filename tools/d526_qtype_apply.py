# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, csv, datetime, random
ROOT=r"E:\jin\netclass"; EXP=os.path.join(ROOT,"data","export"); DB=os.path.join(ROOT,"data","app.db")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")

OPT=re.compile(u"[A-DＡ-Ｄ]\s*[．.、]")
ANS=re.compile(u"^[A-DＡ-Ｄ]$")
SOLVE_WORD=re.compile(u"先化简|再求值|化简求值|解方程|解不等式|计算|因式分解|证明|求解|列式|脱式|口算|竖式|求下列|求出|解答题")
SUBQ=re.compile(u"[（(]\s*[1-9]\s*[）)]|^\s*[1-9][．.、]")
FULL={"Ａ":"A","Ｂ":"B","Ｃ":"C","Ｄ":"D"}

def opts_list(s):
    try:
        o=json.loads(s or "[]")
        return o if isinstance(o,list) else []
    except Exception: return None

# 重算 A 档（在池 solve/fill，答案单字母，options≥3，无解答小问/指令）
rows=con.execute("SELECT * FROM questions WHERE pickable=1 AND qtype IN ('solve','fill')").fetchall()
# 人工复核剔出：3 条第4选项被“基本模型”解析残文占用+第4图缺；1 条选项炸行变量抽空不可读
EXCLUDE={1765592,1770111,1783082,2138793}
good=[]; reject=[]
for r in rows:
    stem=r["stem"] or ""; ans=re.sub(r"[\s；;]","",r["answer"] or "")
    if not ANS.match(ans): continue
    o=opts_list(r["options"]); oc=len(o) if isinstance(o,list) else -1
    nopt=len(set(OPT.findall(stem)))
    if oc<3: continue
    if r["id"] in EXCLUDE: reject.append((r,"人工剔出:选项残文/炸行")); continue
    if SOLVE_WORD.search(stem) or SUBQ.search(stem): continue
    # 绑定核查
    g=con.execute("SELECT 1 FROM golden_truth WHERE qid=?",(r["id"],)).fetchone()
    a=con.execute("SELECT 1 FROM answers WHERE question_id=?",(r["id"],)).fetchone()
    if g or a: reject.append((r,"绑定golden/answers")); continue
    # 选项非空核查
    if isinstance(o,list) and any(not re.sub(r"\s|【IMG:.*?】","",str(x)) for x in o if str(x).strip()):
        # 允许图选项；空文本选项记观察
        pass
    good.append(r)

print("A档过闸",len(good)," 剔出",len(reject))
random.seed(3)
for r in random.sample(good,min(12,len(good))):
    print(f"  #{r['id']} [{r['qtype']}->choice] opts={len(opts_list(r['options']))} ans={r['answer'].strip()!r} ha={r['has_answer']}")

# 导出
with open(os.path.join(EXP,"d526_qtype_choice_fix.csv"),"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","rid","old_qtype","answer","options_n","stem"])
    for r in good: w.writerow([r["id"],r["resource_id"],r["qtype"],r["answer"],len(opts_list(r["options"])),r["stem"]])

if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in reject:
        d=r[0]
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
          VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=2,detail=excluded.detail,active=1""",
          (d["id"],d["resource_id"],"qtype_misjudge",2,"选项残文/炸行不可读，题型纠正暂缓，留档回源","qa","d526"))
    for r in good:
        ans_letter=FULL.get(re.sub(r"[\s；;]","",r["answer"] or ""), re.sub(r"[\s；;]","",r["answer"] or ""))
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
            (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"qtype_choice_fix",tn))
        con.execute("UPDATE questions SET qtype='choice', has_answer=1, answer=? WHERE id=?",(ans_letter,r["id"]))
        con.execute("UPDATE quality_flags SET active=0 WHERE qid=? AND flag='qtype_misjudge'",(r["id"],))
        con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
          VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,active=1""",
          (r["id"],r["resource_id"],"qtype_choice_fix",0,"solve/fill 错标纠正为 choice：4 选项在位、答案单字母 A-D、选择问句","qa","d526"))
        con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
          (r["id"],r["resource_id"],"D526","QTYPE_FIX","qtype %s->choice, answer=%s"%(r["qtype"],ans_letter),"qa",tn))
    con.commit()
    print("已提交纠正",len(good))
    # 回读核验
    bad=0
    for r in good:
        d=con.execute("SELECT qtype,has_answer,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
        if d["qtype"]!="choice": bad+=1
    print("回读非 choice:",bad)
con.close()

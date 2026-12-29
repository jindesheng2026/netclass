# -*- coding: utf-8 -*-
import sqlite3, csv, sys, io, os, re, json, datetime
from collections import defaultdict, Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass"); import qa
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
ap=sys.argv[1] if len(sys.argv)>1 else "--dry"
c=sqlite3.connect(DB,timeout=180000); c.row_factory=sqlite3.Row
c.execute("PRAGMA busy_timeout=300000")

CSV=os.path.join(ROOT,"data","export","d505_eqvar_20261217_2004.csv")
want={"D","F","A2","C","B","A1"}; pool=set()
with open(CSV,encoding="utf-8-sig",newline="") as f:
    for row in csv.DictReader(f):
        if row["bucket"].strip().split(";")[0] in want: pool.add(int(row["qid"]))
db={}
pl=list(pool)
for i in range(0,len(pl),500):
    chunk=pl[i:i+500]; ph2=",".join("?"*len(chunk))
    for r in c.execute(f"SELECT * FROM questions WHERE id IN ({ph2}) AND pickable=1",chunk):
        db[r["id"]]=r

CTX=re.compile(u"解方程|方程组|解不等式|不等式组|化简|求值|计算|因式分解|先化简|脱式|口算|竖式|简便|列式|求[^。？?]{0,12}值")
JUDGE=re.compile(u"^(正确|错误|对|错|√|×|T|F|true|false)$",re.I)
LET=re.compile(u"[A-Za-z𝑥𝑦𝑘𝑎𝑏𝑛]"); EQ=re.compile(u"=|＝"); HAN=re.compile(u"[一-龥]")
IMG=qa.IMG_RE
SCENE=re.compile(u"表|某|商店|工厂|行程|股票|游客|钢笔|水价|水果|快递|电价|营养|阶梯|商场|购进|销售|加工|工人|学校|同学|汽车|火车|轮船|工程|路程|速度|价格|质量|面积|实验|探究|阅读|材料|背景|如图|图象|图像|函数|几何|三角形|四边形|圆|线段|角")
OPT_LET=re.compile(u"[A-D][．.、]")
def oc(r):
    try:
        o=json.loads(r["options"] or "[]"); return len(o) if isinstance(o,list) else 0
    except Exception: return 0

t=defaultdict(list)
for qid,r in db.items():
    stem=r["stem"] or ""; ans=(r["answer"] or "").strip(); txt=IMG.sub("",stem); han=len(HAN.findall(txt))
    nref=sum(len(IMG.findall(r[x] or "")) for x in ("stem","options","answer","analysis"))
    ac=re.sub(r"[【\s】（）()。，,、；;：:．./°′″√×÷\-+；;]","",ans)
    if r["qtype"] in ("solve","fill") and (oc(r)>=2 or OPT_LET.search(txt)) and re.fullmatch(r"[A-DＡ-Ｄ]",ac):
        t["QTYPE_MISJ"].append(r); continue
    if r["qtype"] in ("solve","fill") and oc(r)==0 and (re.fullmatch(r"[A-DＡ-Ｄ]",ac) or JUDGE.match(ac)):
        t["ANL_MIS"].append(r); continue
    if r["qtype"] in ("solve","fill") and CTX.search(txt) and nref==0:
        has_var=bool(LET.search(txt)); has_eq=bool(EQ.search(txt)); ans_bad=ac=="" or JUDGE.match(ac)
        scene=bool(SCENE.search(txt)) and han>=25
        if (not has_var or not has_eq) and ans_bad:
            if scene: t["SCENE_KEEP"].append(r)
            else: t["STRONG"].append(r); continue

# 排除本轮已纠正/剔出
done=set(x["id"] for x in c.execute("SELECT qid AS id FROM quality_flags WHERE flag='qtype_choice_fix' AND active=1"))
done|={1765592,1770111,1783082,2138793}

def bound(qid):
    g=c.execute("SELECT 1 FROM golden_truth WHERE qid=?",(qid,)).fetchone()
    a=c.execute("SELECT 1 FROM answers WHERE question_id=?",(qid,)).fetchone()
    return bool(g or a)

PLAN=[]
for r in t["QTYPE_MISJ"]+t["ANL_MIS"]:
    if r["id"] in done or bound(r["id"]): continue
    PLAN.append((r,"qtype_misjudge",2,"选项未结构化/题型边界存疑，留档回源核对，不自动翻题型(D526)"))
for r in t["STRONG"]+t["SCENE_KEEP"]:
    if r["id"] in done or bound(r["id"]): continue
    PLAN.append((r,"ha_hold_review",2,"求解语境式子/变量抽空或答案空缺，文本层不可重建，留档回源补答案/重抽(D526)"))

# 已有活跃标统计
have=defaultdict(set)
for r in c.execute("SELECT qid,flag FROM quality_flags WHERE active=1"):
    have[r["flag"]].add(r["qid"])
new=[]; skip=[]
for r,flag,sev,detail in PLAN:
    if r["id"] in have[flag]: skip.append((r["id"],flag))
    else: new.append((r,flag,sev,detail))
print("复算: QTYPE_MISJ",len(t["QTYPE_MISJ"]),"ANL_MIS",len(t["ANL_MIS"]),"STRONG",len(t["STRONG"]),"SCENE",len(t["SCENE_KEEP"]))
print("挂标计划: 新增",len(new)," 已有同标跳过",len(skip))
print("  新增 qtype_misjudge:",sum(1 for _,f,_,_ in new if f=="qtype_misjudge"))
print("  新增 ha_hold_review:",sum(1 for _,f,_,_ in new if f=="ha_hold_review"))
fc=Counter(f for _,f,_,_ in new)
print("明细:",dict(fc))

# 导出留档清单
with open(os.path.join(EXP,"d526_review_flags.csv"),"w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["qid","rid","flag","sev","qtype","answer","stem"])
    for r,flag,sev,detail in new:
        w.writerow([r["id"],r["resource_id"],flag,sev,r["qtype"],r["answer"],r["stem"]])

if ap=="--apply":
    tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r,flag,sev,detail in new:
        c.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
          VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,detail=excluded.detail,active=1""",
          (r["id"],r["resource_id"],flag,sev,detail,tn,"d526"))
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
          (r["id"],r["resource_id"],"D526","REVIEW_HOLD",detail,"qa",tn))
    c.commit()
    print("已提交留档挂标",len(new))
    chk=c.execute("SELECT COUNT(*) FROM quality_flags WHERE source='d526' AND active=1").fetchone()[0]
    print("回读 d526 活跃标:",chk)
c.close()

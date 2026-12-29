# -*- coding: utf-8 -*-
# D518 讲义/例句段识别 dry：剔除含空位/判断后缀/选项/问号/指令的真考题
import sys, os, re, sqlite3, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
ans_shell=re.compile(u'[(（]\\s*[1-9]\\s*[)）]')
tail_frag=re.compile(u'[+\\-－−﹣×÷=≤≥＜＞(（,，/或]$')

# 真考题信号：空位 / 判断对错后缀 / 选择标签 / 问号 / 指令 / 选项非空
BLANK=re.compile(u'（\\s*）|\\(\\s*\\)|_{2,}|＿{2,}|□|☆\\s*÷|\\(\\s*[A-D]\\s*\\)')
JUDGE=re.compile(u'判断对错|判断正误|对\\s*错|对\\s*\\(|正确|错误|判断（|判断$')
LBL=re.compile(u'[A-DＡ-Ｄ][．.、]')
QM=re.compile(u'[？?]')
IMPER=re.compile(u'请|把|将|填|选|判断|计算|求|画|作|连线|比较|选择|数一数|看一看|圈|涂|分一|列式|证明|化简|估算|填空|列式计算|解答|写出|标出|连一连|口算|竖式|直接写得数')

rows=con.execute("SELECT id,resource_id,qtype,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
lect=[]; real=0
for r in rows:
    st=nz(r["stem"]); a=nz(r["answer"]); an=nz(r["analysis"]); op=nz(r["options"])
    if len(st)<6: continue
    ans_bad=(not a) or (not ans_shell.sub(u"",a).strip()) or (tail_frag.search(a) and not re.search(u'[0-9)）。°%]$',a))
    anl_bad=(not an) or len(an)<30
    if not (ans_bad and anl_bad): continue
    op_clean=op.strip("[] ").strip("'\"")
    signals=[bool(BLANK.search(st)),bool(JUDGE.search(st)),bool(LBL.search(st)),
             bool(QM.search(st)),bool(IMPER.search(st)),bool(op_clean),
             r["qtype"] in ("choice",)]
    if any(signals):
        real+=1
    else:
        lect.append((r['id'],r['resource_id'],r['qtype'],st[:54].replace("\n"," ")))

print("双缺候选:",real+len(lect)," 真考题(漏答/回填):",real," 纯陈述段(讲义/例句候选):",len(lect))
qc=collections.Counter(x[2] for x in lect)
print("陈述段 qtype 分布:",dict(qc.most_common()))
print("\n--- 陈述段抽样 40 ---")
for x in lect[:40]:
    print("  #%d rid=%s q=%s 干:%s"%(x[0],x[1],x[2],x[3]))
con.close()

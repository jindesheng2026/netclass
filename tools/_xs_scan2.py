# -*- coding: utf-8 -*-
"""跨科错配扫描 v2：只保留高排他词，按卷级占比判定，合卷单列"""
import sys, os, sqlite3, collections, csv, time, re
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"; OUT = r"E:\jin\netclass\data\export"

PHY = ("电压表","电流表","滑动变阻器","欧姆定律","伏安法","串联电路","并联电路","电阻率","电动势",
       "焦耳定律","比热容","热值","滑轮组","杠杆平衡","物距","像距","凸透镜","凹透镜","阿基米德",
       "液体压强","大气压","连通器","机械效率","动能定理","机械能守恒","电场强度","电势差",
       "磁感应强度","安培力","洛伦兹力","法拉第","楞次定律","简谐运动","单摆","折射率","全反射",
       "光电效应","核反应","半衰期","内燃机","热机效率","电荷量","元电荷")
CHE = ("化学方程式","化学式","相对原子质量","摩尔质量","物质的量","阿伏加德罗","化合价","离子方程式",
       "电离方程式","溶质质量分数","酸碱中和","氧化还原","催化剂","蒸发结晶","分液","萃取","焰色反应",
       "元素周期表","元素周期律","共价键","离子键","化学平衡","电离平衡","水解","电解池","原电池",
       "电极反应","同分异构","官能团","酯化","加成反应","取代反应","消去反应","聚合反应","摩尔浓度")
BIO = ("细胞壁","细胞膜","细胞核","细胞质","叶绿体","线粒体","核糖体","高尔基体","光合作用","呼吸作用",
       "蒸腾作用","染色体","DNA","基因","遗传","变异","生态系统","食物链","食物网","种群","群落",
       "有丝分裂","减数分裂","神经元","反射弧","激素调节","抗原","抗体","细胞分裂","组织培养")
MAT = ("解方程","函数解析式","一次函数","二次函数","反比例函数","不等式组","相似三角形","全等三角形",
       "勾股定理","圆周角","弧长","扇形面积","概率","统计图","坐标系","对称轴","顶点坐标","判别式",
       "数列","导数","积分","圆锥曲线","椭圆","双曲线","抛物线","三角函数","正弦","余弦","正切",
       "向量","对数","指数函数","立体几何","三视图","因式分解","分式方程","二元一次方程组","一元二次方程")
VOC = {"物理":PHY, "化学":CHE, "生物":BIO, "数学":MAT}
MIX = re.compile(r"理综|文综|科学|百科|竞赛|跨学科|综合|学业水平|会考|联考|月考")

conn = sqlite3.connect(DB); conn.row_factory = sqlite3.Row
res = {r["id"]: dict(r) for r in conn.execute(
    "SELECT id,name,subject,path,question_count,grade FROM resources")}
per = collections.defaultdict(lambda: collections.Counter())
ev = collections.defaultdict(lambda: collections.Counter())
qtot = collections.Counter()
t0 = time.time(); n = 0
for rid, qid, stem in conn.execute("SELECT resource_id, id, stem FROM questions"):
    n += 1
    if not stem: continue
    qtot[rid] += 1
    r = res.get(rid); own = r["subject"] if r else ""
    if own not in VOC: continue
    hits = {}
    for sub, words in VOC.items():
        got = [w for w in words if w in stem]
        if got:
            hits[sub] = got
            per[rid][sub] += 1
            if sub != own:
                for w in got[:2]: ev[rid][w] += 1
print("扫描", n, "题", round(time.time()-t0,1), "s", flush=True)

A=[]; B=[]; MIXED=[]
for rid, cnt in per.items():
    r = res.get(rid)
    if not r: continue
    own = r["subject"]; qn = qtot.get(rid, 0) or 1
    o = cnt.get(own, 0)
    ov, os_ = max([(v,k) for k,v in cnt.items() if k != own] or [(0,"")])
    if ov == 0: continue
    if MIX.search((r["name"] or "") + " " + (r["path"] or "")):
        MIXED.append((rid, ov, os_, o, qn, cnt)); continue
    if ov >= 5 and ov >= 0.3*qn and o <= 0.1*qn:
        A.append((rid, ov, os_, o, qn, cnt))
    elif ov >= 3 and ov >= 0.2*qn and o == 0:
        B.append((rid, ov, os_, o, qn, cnt))

def dump(rows, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["资源id","卷名","标学科","题数","本学科命中","他科","他科命中","他科占比","证据词","年级","路径"])
        for rid, ov, os_, o, qn, cnt in sorted(rows, key=lambda x: -x[3]/max(x[4],1)):
            r = res[rid]
            words = ",".join(f"{k}:{v}" for k,v in ev[rid].most_common(6))
            w.writerow([rid, r["name"], r["subject"], qn, o, os_, ov, "%.0f%%" % (100*ov/max(qn,1)),
                        words, r["grade"] or "", r["path"] or ""])
dump(A, os.path.join(OUT,"跨科错配_卷级_强_20261206.csv"))
dump(B, os.path.join(OUT,"跨科错配_卷级_中_20261206.csv"))
dump(MIXED, os.path.join(OUT,"跨科错配_合卷_20261206.csv"))
print("A", len(A), "B", len(B), "合卷", len(MIXED), flush=True)
print("\n== A 类逐条 ==", flush=True)
for rid, ov, os_, o, qn, cnt in sorted(A, key=lambda x: -x[3]/max(x[4],1)):
    r = res[rid]
    print(f"{rid:>6} 标{r['subject']} 实{os_} 题{qn} 本{o} 他{ov} {100*ov/max(qn,1):.0f}% | {r['name'][:40]} | {','.join(list(ev[rid])[:4])}", flush=True)
print("\n== B 类逐条 ==", flush=True)
for rid, ov, os_, o, qn, cnt in sorted(B, key=lambda x: -x[3]/max(x[4],1)):
    r = res[rid]
    print(f"{rid:>6} 标{r['subject']} 实{os_} 题{qn} 本{o} 他{ov} {100*ov/max(qn,1):.0f}% | {r['name'][:40]} | {','.join(list(ev[rid])[:4])}", flush=True)

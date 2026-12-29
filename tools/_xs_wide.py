# -*- coding: utf-8 -*-
"""用宽口径重跑一遍，存成 v1 文件名，供人工核对"""
import sys, os, sqlite3, collections, csv, time
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"; OUT = r"E:\jin\netclass\data\export"
PHY = ("电流","电压","电阻","欧姆","电功率","焦耳","浮力","压强","透镜","焦距","折射","机械能","比热容",
       "滑轮","杠杆","磁场","电磁感应","串联","并联","重力","摩擦力","动能","势能","加速度","电场",
       "电势","动量","热机","内能","电荷","电压表","电流表","伏安法","安培","阿基米德")
CHE = ("化学方程式","化学式","溶液","溶质","物质的量","摩尔","氧化","还原反应","酸碱","离子","化合价",
       "沉淀","燃烧","催化剂","电解","元素周期","蒸馏","萃取","合金","水解","电离","中和反应")
BIO = ("细胞","光合作用","呼吸作用","DNA","基因","染色体","生态系统","种群","器官","酶","遗传",
       "细胞膜","叶绿体","激素","蛋白质","核酸","显微镜","食物链")
MAT = ("函数","方程","不等式","三角形","相似","全等","圆周角","抛物线","概率","数列","导数","积分",
       "坐标系","一次函数","二次函数","勾股","三角函数","向量","集合","对数","指数","圆锥曲线","判别式")
VOC = {"物理":PHY,"化学":CHE,"生物":BIO,"数学":MAT}
conn = sqlite3.connect(DB); conn.row_factory = sqlite3.Row
res = {r["id"]: dict(r) for r in conn.execute("SELECT id,name,subject,path,question_count,grade FROM resources")}
per = collections.defaultdict(lambda: collections.Counter()); qtot = collections.Counter()
ev = collections.defaultdict(lambda: collections.Counter())
for rid, qid, stem in conn.execute("SELECT resource_id, id, stem FROM questions"):
    if not stem: continue
    qtot[rid] += 1
    r = res.get(rid); own = r["subject"] if r else ""
    if own not in VOC: continue
    for sub, words in VOC.items():
        got = [w for w in words if w in stem]
        if got:
            per[rid][sub] += 1
            if sub != own:
                for w in got[:2]: ev[rid][w] += 1
rows = []
for rid, cnt in per.items():
    r = res.get(rid)
    if not r or r["subject"] not in VOC: continue
    own = r["subject"]; o = cnt.get(own, 0)
    ov, os_ = max([(v,k) for k,v in cnt.items() if k != own] or [(0,"")])
    if ov >= 3 and (ov > o*2 or o == 0):
        rows.append([rid, r["name"], own, os_, qtot.get(rid,0), o, ov, "；".join(f"{k}{v}" for k,v in ev[rid].most_common(5)), r["grade"] or "", r["path"] or ""])
with open(os.path.join(OUT,"跨科错配_候选_宽_20261206.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["资源id","卷名","标学科","他科","题数","本学科命中","他科命中","证据词","年级","路径"])
    for r in sorted(rows, key=lambda x:-x[6]): w.writerow(r)
print("宽口径候选", len(rows), "份（含同名重复）", flush=True)

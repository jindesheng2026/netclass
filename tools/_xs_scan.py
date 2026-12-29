# -*- coding: utf-8 -*-
"""全库跨科错配扫描。只出清单，不动数据。
卷级：他科强词题数远超本学科强词题数 → 疑似整卷错标
题级：本学科零命中、他科命中>=2 词 → 零星错配候选
"""
import sys, os, sqlite3, collections, csv, time
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export"

PHY = ("电流","电压","电阻","欧姆","电功率","电能表","焦耳","浮力","压强","透镜","焦距","折射","反射光",
       "机械能","比热容","滑轮","杠杆","磁场","电磁感应","串联","并联","重力","摩擦力","动能","势能",
       "加速度","匀变速","电场","电势","磁通量","动量","热机","内能","汽化","液化","凝固","升华",
       "电荷","电压表","电流表","伏安法","通电螺线","安培","伏特","牛顿第一定律","二力平衡","浮沉","阿基米德")
CHE = ("化学式","化学方程式","溶液","溶质","溶剂","物质的量","摩尔","氧化","还原反应","酸碱","pH","离子",
       "化合价","沉淀","燃烧","催化剂","电解","元素周期","分子式","蒸馏","萃取","合金","水解","电离",
       "中和反应","化学键","摩尔质量","物质的量浓度")
BIO = ("细胞","光合作用","呼吸作用","DNA","基因","染色体","生态系统","种群","器官","组织液","酶","遗传",
       "细胞膜","叶绿体","神经调节","激素","有丝分裂","减数分裂","蛋白质","核酸","显微镜","食物链")
MAT = ("函数","方程","不等式","三角形","相似","全等","圆周角","抛物线","概率","数列","导数","积分",
       "坐标系","一次函数","二次函数","勾股","三角函数","向量","集合","对数","指数","圆锥曲线",
       "立体几何","判别式","解集","对称轴","根号")
VOC = {"物理":PHY, "化学":CHE, "生物":BIO, "数学":MAT}

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
res = {r["id"]: dict(r) for r in conn.execute(
    "SELECT id,name,subject,path,question_count,grade,stage FROM resources")}
print("资源", len(res), flush=True)

per = collections.defaultdict(lambda: collections.Counter())   # rid -> 科 -> 命中题数
ev = collections.defaultdict(lambda: collections.Counter())    # rid -> 非本学科词 -> 次数
qtot = collections.Counter()
qextra = []
t0 = time.time(); n = 0
for rid, qid, stem in conn.execute("SELECT resource_id, id, stem FROM questions"):
    n += 1
    if n % 200000 == 0:
        print("  已扫", n, round(time.time()-t0,1), "s", flush=True)
    if not stem:
        continue
    qtot[rid] += 1
    r = res.get(rid)
    own = r["subject"] if r else ""
    if own not in VOC:
        continue
    hits = {}
    for sub, words in VOC.items():
        got = [w for w in words if w in stem]
        if got:
            hits[sub] = got
            per[rid][sub] += 1
            if sub != own:
                for w in got[:3]:
                    ev[rid][w] += 1
    if own not in hits and "物理" not in hits and "化学" not in hits and "生物" not in hits:
        continue
    other = [s for s in hits if s != own]
    if other and own not in hits:
        nw = sum(len(hits[s]) for s in other)
        if nw >= 2:
            qextra.append((qid, rid, own, ",".join(other), nw, (stem or "")[:140].replace("\n", " ")))
print("扫描完成", n, "题", round(time.time()-t0,1), "s", flush=True)

A = []; B = []
for rid, cnt in per.items():
    r = res.get(rid)
    if not r: continue
    own = r["subject"]
    if own not in VOC: continue
    o = cnt.get(own, 0)
    other_sub = max([(v, k) for k, v in cnt.items() if k != own] or [(0, "")])
    ov, os_ = other_sub
    if ov >= 5 and ov > o * 2:
        A.append((rid, ov, os_, o, cnt))
    elif ov >= 3 and o == 0:
        B.append((rid, ov, os_, o, cnt))

def dump(rows, path, tag):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["资源id","卷名","标学科","题数","本学科命中题","他科","他科命中题","证据词","年级","路径"])
        for rid, ov, os_, o, cnt in sorted(rows, key=lambda x: -x[1]):
            r = res[rid]
            words = ",".join([f"{k}:{v}" for k, v in ev[rid].most_common(6)])
            w.writerow([rid, r["name"], r["subject"], qtot.get(rid, 0), o, os_, ov, words,
                        r["grade"] or "", r["path"] or ""])
    print(tag, len(rows), "份 →", path, flush=True)

dump(A, os.path.join(OUT, "跨科错配_卷级_强_20261206.csv"), "A 类整卷错标")
dump(B, os.path.join(OUT, "跨科错配_卷级_中_20261206.csv"), "B 类整卷可疑")
with open(os.path.join(OUT, "跨科错配_题级_20261206.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["题id","资源id","标学科","他科","命中词数","题干片段"])
    for row in qextra[:15000]:
        w.writerow(row)
print("C 类题级候选", len(qextra), "条（导出前 15000）", flush=True)

print("\n=== 按学科对汇总（A 类） ===", flush=True)
for k, v in collections.Counter((res[x[0]]["subject"], x[2]) for x in A).most_common():
    print("  标", k[0], "实", k[1], ":", v, "份", flush=True)
print("\n=== 按学科对汇总（B 类） ===", flush=True)
for k, v in collections.Counter((res[x[0]]["subject"], x[2]) for x in B).most_common():
    print("  标", k[0], "实", k[1], ":", v, "份", flush=True)

# -*- coding: utf-8 -*-
"""全库跨科错配扫描：卷级判定 + 题级零星，只出清单不动数据"""
import sys, os, sqlite3, collections, csv, time
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"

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
       "立体几何","判别式","解集","对称轴","根号","证明")
VOC = {"物理":PHY, "化学":CHE, "生物":BIO, "数学":MAT}
SUBJECTS = list(VOC)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
res = {r["id"]: dict(r) for r in conn.execute("SELECT id,name,subject,path,question_count FROM resources")}
print("资源", len(res), flush=True)

hit = collections.defaultdict(lambda: collections.Counter())   # rid -> 科目 -> 题数
wordhit = collections.defaultdict(lambda: collections.Counter())  # rid -> 词 -> 次数
qtot = collections.Counter()
extra = []   # 题级：本学科零命中、他科有命中的题
t0 = time.time()
n = 0
cur = conn.execute("SELECT resource_id, id, stem FROM questions")
for rid, qid, stem in cur:
    n += 1
    if not stem:
        continue
    qtot[rid] += 1
    s = stem
    for sub, words in VOC.items():
        for w in words:
            if w in s:
                if sub not in hit[rid] or True:
                    pass
                hit[rid][sub] += 0
                wordhit[rid][w] += 1
                break_ = False
    # 上面写法慢且重复计数，改为直接判断每题命中的科目集合
    if n % 200000 == 0:
        print("扫描", n, "题", round(time.time()-t0,1), "s", flush=True)
print("扫描完成", n, round(time.time()-t0,1), "s", flush=True)

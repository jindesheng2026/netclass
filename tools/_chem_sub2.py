# -*- coding: utf-8 -*-
"""化学非选择题细分 v2：计算 → 流程 → 实验 → 科普；推断/原理/填空式归未分"""
import sys, re, random, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"

RX_CALC = re.compile(r"试计算|计算结果|求[^，。；]{0,14}(质量分数|质量|体积|浓度|产率|多少)|解[:：]?\s*设|设[^，。；]{0,12}的质量为")
RX_OPS  = re.compile(r"操作示意图|仪器名称|操作步骤|配制|量筒|胶头滴管|指出[^。]{0,8}错误|玻璃棒的作用")
RX_FLOW = re.compile(r"流程|酸浸|碱浸|浸出|滤渣|滤液|母液|煅烧|焙烧|产率|该工艺")
RX_EXP_K = re.compile(r"猜想|假设|设计实验|实验方案|控制变量|气密性|探究|验证|实验步骤|实验现象")
RX_EXP_D = re.compile(r"装置|仪器|试管|集气瓶|发生装置|收集")
RX_SCI = re.compile(r"阅读|短文|科普|资料|我国|科学家|社会|生活|环境|能源|资源|材料|应用")

def classify(s):
    if not s: return None
    body = s
    # 1 综合计算：明确要算某个量，且不是溶液配制/仪器操作题
    if RX_CALC.search(body) and not ("操作示意图" in body or "仪器名称" in body):
        return "综合计算"
    # 2 工艺流程
    if RX_FLOW.search(body):
        return "工艺流程"
    # 3 实验探究：有探究性标志，或有装置图 + 实验任务
    if RX_EXP_K.search(body):
        return "实验探究"
    if RX_EXP_D.search(body) and re.search(r"回答|填空|写出|填写|选择|作用|目的", body):
        return "实验探究"
    # 4 科普阅读：长材料 + 情境词，且没有计算/装置任务
    if len(body) >= 150 and RX_SCI.search(body) and not RX_EXP_D.search(body):
        return "科普阅读"
    return None

conn = sqlite3.connect(DB); conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.stem FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE r.subject='化学' AND q.qtype='solve'""").fetchall()
dist = {}; samples = {}
for r in rows:
    lab = classify(r["stem"] or "") or "未分"
    dist[lab] = dist.get(lab, 0) + 1
    samples.setdefault(lab, []).append((r["id"], (r["stem"] or "")[:105].replace("\n", " ")))
print("化学 solve", len(rows))
for k in ("科普阅读","实验探究","工艺流程","综合计算","未分"):
    print(f"  {k}: {dist.get(k,0)} ({100*dist.get(k,0)/len(rows):.1f}%)")
random.seed(11)
for k in ("科普阅读","实验探究","工艺流程","综合计算","未分"):
    arr = samples.get(k, []); print(f"\n--- {k}")
    for qid, s in random.sample(arr, min(6, len(arr))):
        print(f"  [{qid}] {s}")

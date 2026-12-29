# -*- coding: utf-8 -*-
"""化学非选择题细分打标：科普阅读 / 实验探究 / 工艺流程 / 综合计算
干跑：python tools\_chem_sub.py
写库：python tools\_chem_sub.py --write
顺序：噪声剔除 -> 综合计算 -> 工艺流程 -> 实验探究 -> 科普阅读 -> 未分
"""
import sys, re, random, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
WRITE = "--write" in sys.argv
DB = r"E:\jin\netclass\data\app.db"

RX_CALC = re.compile(r"试计算|计算结果|(求|计算)[^。]{0,20}(质量分数|溶质质量分数|质量|体积|浓度|产率|多少)")
RX_NUM  = re.compile(r"\d+\s*(g|mL|L|%|克|毫升)")
RX_OPS  = re.compile(r"仪器名称|操作示意图|指出[^。]{0,8}错误|玻璃棒的作用")
RX_FLOW = re.compile(r"流程")
RX_FLOW2= re.compile(r"浸出|酸浸|碱浸|滤渣|滤液|母液|煅烧|焙烧")
RX_FLOW3= re.compile(r"制取|制备|提纯|回收|原料|生产|工业")
RX_EXP  = re.compile(r"猜想|假设|设计实验|实验方案|控制变量|气密性|探究|验证|实验步骤|实验现象")
RX_DEV  = re.compile(r"装置|仪器|试管|集气瓶")
RX_SCI  = re.compile(r"阅读|短文|科普|资料")
RX_SCI2 = re.compile(r"我国|科学家|社会|生活|材料|能源|环境|资源")
RX_ANS  = re.compile(r"[（(]\s*\d+(\.\d+)?\s*分[）)]")

def classify(s):
    if not s or len(s) < 25:
        return None
    if len(RX_ANS.findall(s)) >= 3 and s.count("？") == 0:   # 答案片段混入题干
        return None
    if RX_CALC.search(s) and RX_NUM.search(s) and not RX_OPS.search(s):
        return "综合计算"
    if RX_FLOW.search(s) or (RX_FLOW2.search(s) and RX_FLOW3.search(s)):
        return "工艺流程"
    if RX_EXP.search(s):
        return "实验探究"
    if RX_DEV.search(s) and re.search(r"回答下列问题|填写|填空", s):
        return "实验探究"
    if (RX_SCI.search(s) or (len(s) >= 200 and RX_SCI2.search(s) and not RX_DEV.search(s))) and not RX_CALC.search(s):
        return "科普阅读"
    return None

conn = sqlite3.connect(DB); conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.stem FROM questions q JOIN resources r ON r.id=q.resource_id
                       WHERE r.subject='化学' AND q.qtype='solve'""").fetchall()
dist = {}; samples = {}
for r in rows:
    lab = classify(r["stem"] or "") or "未分"
    dist[lab] = dist.get(lab, 0) + 1
    samples.setdefault(lab, []).append((r["id"], (r["stem"] or "")[:90].replace("\n", " ")))
print("化学 solve", len(rows))
for k in ("科普阅读","实验探究","工艺流程","综合计算","未分"):
    print(f"  {k}: {dist.get(k,0)} ({100*dist.get(k,0)/len(rows):.1f}%)")
random.seed(31)
for k in ("科普阅读","实验探究","工艺流程","综合计算","未分"):
    arr = samples.get(k, []); print(f"\n--- {k}")
    for qid, s in random.sample(arr, min(3, len(arr))):
        print(f"  [{qid}] {s}")

if WRITE:
    cur = conn.cursor(); n = 0
    for r in rows:
        cur.execute("UPDATE questions SET sub=? WHERE id=?", (classify(r["stem"] or ""), r["id"])); n += 1
    conn.commit()
    print("\n已写库", n)

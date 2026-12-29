# -*- coding: utf-8 -*-
import sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass\tools")
sys.stdout.reconfigure(encoding="utf-8")
import importlib.util
spec = importlib.util.spec_from_file_location("tp", r"E:\jin\netclass\tools\_tag_phys_sub.py")
# 不执行 main，只借 tag 函数：直接复制规则
import re
RX_SCI = re.compile(r"科普|阅读材料|阅读短文|回答问题|综合实践|问题背景|【问题】|材料[一二三]|请你阅读")
RX_DRAW = re.compile(r"画出|作图|作图痕迹|完成光路|补全光路|请在图中|在图中(?:画|标|作)|用笔画线|标明|作出[^。；]{0,20}(?:示意图|光路|力臂|光线|受力|图)|画[^。；]{0,10}(?:示意图|力臂|光线|光路)")
RX_EXP = re.compile(r"实验|探究|器材|操作步骤|读数")
RX_CALC = re.compile(r"求|计算|g取|已知|解：")
RX_SUBQ = re.compile(r"[（(]\s*1\s*[）)]")
def tag(s):
    s = s or ""
    if RX_SCI.search(s): return "科普"
    if RX_DRAW.search(s): return "作图"
    if RX_EXP.search(s) and RX_SUBQ.search(s): return "实验"
    if RX_CALC.search(s) and (RX_SUBQ.search(s) or "g取" in s or "计算" in s): return "计算"
    return "未分"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("物理资源 stage:", c.execute("select stage, count(*) from resources where subject='物理' group by stage").fetchall())
print("物理 solve 按 stage:", c.execute("select r.stage, count(*) from questions q join resources r on q.resource_id=r.id where r.subject='物理' and q.qtype='solve' group by r.stage").fetchall())
from collections import Counter
ct = Counter(); cg = Counter()
for st, gd, stem in c.execute("select r.stage, r.grade, q.stem from questions q join resources r on q.resource_id=r.id where r.subject='物理' and q.qtype='solve'"):
    if (st or '') != '初中': continue
    ct[tag(stem)] += 1; cg[(gd or '', tag(stem))] += 1
print("初中 sub 分布:", dict(ct))
print("初中 grade×sub:", sorted(cg.items())[:30])

# -*- coding: utf-8 -*-
"""D517 错位串题初扫：题干主题词 vs 解析主题词脱钩 + 答案形态不符题型。
dry 只在指定 rid 集合或全库捞嫌疑，逐条回库复核原文后再定档。"""
import sqlite3, os, sys, re, ast

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row

# 数学/理科主题概念词（可成对，命中即计主题集）
THEME = [
    "抛物线", "对称轴", "顶点", "矩形", "正方形", "全等", "相似", "三角形", "平行四边形",
    "一次函数", "二次函数", "反比例函数", "函数图象", "最优纵横值", "优雅抛物线",
    "分式", "根式", "不等式", "方程组", "一元二次", "整式", "单项式", "多项式", "二次三项式",
    "概率", "频率", "频数", "方差", "平均数", "方程组", "圆", "切线", "弧", "扇形",
    "十全数", "四位数", "新运算", "实数", "有理数", "绝对值", "相反数", "科学记数",
    "行程", "工程", "利润", "增长率", "统计", "图表", "数轴", "坐标", "因式分解",
    "因式", "勾股", "正弦", "余弦", "正切", "三角函数", "圆心", "半径",
]
THEME = sorted(set(THEME), key=len, reverse=True)

CHOICE_ANS = re.compile(r"^[A-DＡ-Ｄ]")
# 答案带小问分段编号 (1)(2) / ①②③ / 坐标括号 / 函数解析式
SEG_ANS = re.compile(r"[（(]\s*[1-9]\s*[)）]|①|②|③|y\s*=|𝑦\s*=|𝑥2|x²|x2")

def themes(text):
    t = text or ""
    return [w for w in THEME if w in t]

def scan(r):
    stem, ana, ans, qtype = r["stem"] or "", r["analysis"] or "", r["answer"] or "", r["qtype"] or ""
    if not stem.strip():
        return None
    st, at = themes(stem), themes(ana)
    inter = set(st) & set(at)
    # 答案形态不符：选择/判断题却出现分段小问/解析式答案
    shape_bad = False
    if qtype in ("choice", "judge"):
        if SEG_ANS.search(ans) and not CHOICE_ANS.match(ans.strip()):
            shape_bad = True
    # 主题脱钩：题干有主题词、解析有主题词，且交集为空，解析非空
    hook = bool(st) and bool(at) and not inter and len(ana) >= 30
    if shape_bad or hook:
        return ("shape" if shape_bad else "") + ("hook" if hook else ""), st, at, inter
    return None

rid_filter = sys.argv[1:]
rows = con.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,pickable,images FROM questions")
hit = []
for r in rows:
    if rid_filter and str(r["resource_id"]) not in rid_filter:
        continue
    res = scan(r)
    if res:
        tag, st, at, inter = res
        hit.append((r["id"], r["resource_id"], r["seq"], r["qtype"], r["pickable"], tag, st, at, r["answer"]))

print("嫌疑", len(hit))
for qid, rid, seq, qtype, pk, tag, st, at, ans in hit:
    print("-" * 80)
    print("#%d rid=%s seq=%s %s pickable=%s [%s]" % (qid, rid, seq, qtype, pk, tag))
    print("  stem主题:", st)
    print("  ana主题:", at)
    print("  answer:", repr((ans or "")[:60]))
con.close()

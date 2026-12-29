# -*- coding: utf-8 -*-
"""stage_guess 单元用例 + 全库自洽性检查"""
import os, re, sys, sqlite3, collections
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import stage_guess
from catalog import infer

CASES = [
    # (name, path_parts, expect_stage, expect_grade)
    ("化学—高一年级调研考试 期末化学.pdf", ["小学", "一年级", "化学"], "高中", "高一"),
    ("洋浦中学第一学期初一年级地理试题.doc", ["小学", "一年级", "地理"], "初中", "七年级"),
    ("2022年初三年级质量检测数学参考答案.pdf", ["小学", "六年级", "数学"], "初中", "九年级"),
    ("2020 年第七届鹏程杯数学邀请赛七年级试卷.pdf", ["小学", "六年级", "数学"], "初中", "七年级"),
    ("2013年广安高中阶段教育学校招生考试.doc", ["初中", "九年级"], "初中", "九年级"),
    ("2013年宁夏初中毕业暨高中招生考试--历史.doc", ["高中"], "初中", "九年级"),
    ("新高考地区高2024届高二（上）期中模拟试题一（原卷版）.docx", ["高中", "高二"], "高中", "高二"),
    ("2020年高级北初一开学考数学试卷及答案.pdf", ["小升初"], "初中", "七年级"),
    ("小学一年级数学上册期中考试卷.doc", ["小学", "一年级", "数学"], "小学", "一年级"),
    ("2020小升初人朝英语考试.pdf", ["小升初"], "小学", "六年级"),
    ("第4单元 化学式与化学方程式（考点卷）.pdf", ["初中", "九年级", "化学"], "初中", "九年级"),
    ("函数与导数综合训练.pdf", ["其他"], "高中", None),
    ("四则运算练习.pdf", ["其他"], "小学", None),
]
bad = 0
for name, parts, es, eg in CASES:
    g = stage_guess.judge(name, parts)
    ok = (g["stage"] == es) and (eg is None or g["grade"] == eg)
    bad += (not ok)
    print("%s %-52s 判=%-4s/%-3s 期望=%-4s/%-3s (%s)" % ("OK " if ok else "XX ", name[:50], g["stage"], g["grade"], es, eg or "-", g["why"]))
print("用例失败", bad, "/", len(CASES))

c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
inc = 0; ex = []
for r in c.execute("SELECT id, name, path, stage, grade FROM resources"):
    parts = [p for p in re.split(r"[\\/]", r["path"] or "") if p]
    st, gr = infer(parts, r["name"] or "")[:2]
    if not stage_guess.consistent(st, gr):
        inc += 1
        if len(ex) < 5:
            ex.append((r["id"], r["name"][:40], st, gr))
print("\n全库 infer 出 stage/grade 自洽性：不自洽 %d 卷" % inc, ex)

# 库里现有 stage/grade 冲突
n = 0
for r in c.execute("SELECT id, name, stage, grade FROM resources"):
    if not stage_guess.consistent(r["stage"], r["grade"]):
        n += 1
print("库里现有 stage/grade 冲突 %d 卷" % n)

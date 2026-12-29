# -*- coding: utf-8 -*-
"""给物理解答题打「题型细分」（sub）：作图 / 实验 / 计算 / 科普 / 综合。

只处理 subject='物理' 且 qtype='solve' 的题；判定顺序 科普/综合 → 作图 → 实验 → 计算，
都不像就留空（组卷时按普通解答题兜底）。先 dry-run 看分布和样本，确认后再写库。
用法：python tools/_tag_phys_sub.py [--write]
"""
import sys, re, sqlite3, random

sys.stdout.reconfigure(encoding="utf-8")
DB = r"E:\jin\netclass\data\app.db"
WRITE = "--write" in sys.argv

# 科普/综合：整段材料 + 连续小问，题干往往很长
RX_SCI = re.compile(r"科普|阅读材料|阅读短文|回答问题|综合实践|问题背景|【问题】|材料[一二三]|请你阅读")
# 作图：画图指令，必须带「图/光路/力臂/受力/光线」这类宾语，避免「作出判断」误判
RX_DRAW = re.compile(
    r"画出|作图|作图痕迹|完成光路|补全光路|请在图中|在图中(?:画|标|作)|用笔画线|"
    r"标明|作出[^。；]{0,20}(?:示意图|光路|力臂|光线|受力|图)|画[^。；]{0,10}(?:示意图|力臂|光线|光路)"
)
RX_EXP = re.compile(r"实验|探究|器材|操作步骤|读数")
RX_CALC = re.compile(r"求|计算|g取|已知|解：")
RX_SUBQ = re.compile(r"[（(]\s*1\s*[）)]")


def tag(stem):
    s = stem or ""
    if RX_SCI.search(s):
        return "科普"
    # 实验优先于作图：实验探究题里常带「请画出/请连接」小问，纯作图题一般没有「实验」字样
    if RX_EXP.search(s) and RX_SUBQ.search(s):
        return "实验"
    if RX_DRAW.search(s):
        return "作图"
    if RX_CALC.search(s) and (RX_SUBQ.search(s) or "g取" in s or "计算" in s):
        return "计算"
    return ""


def main():
    c = sqlite3.connect(DB)
    c.execute("PRAGMA journal_mode=WAL")
    if 'sub' not in [r[1] for r in c.execute("PRAGMA table_info(questions)")]:
        c.execute("ALTER TABLE questions ADD COLUMN sub TEXT")
        c.commit()
    ids = [r[0] for r in c.execute(
        "SELECT q.id FROM questions q JOIN resources r ON r.id=q.resource_id "
        "WHERE r.subject='物理' AND q.qtype='solve'")]
    print("物理 solve:", len(ids))
    stat, samples, rows = {}, {k: [] for k in ("作图", "实验", "计算", "科普", "")}, []
    cur = c.cursor()
    for i in range(0, len(ids), 800):
        chunk = ids[i:i + 800]
        for qid, stem in cur.execute(
                "SELECT id, stem FROM questions WHERE id IN (%s)" % ",".join("?" * len(chunk)), chunk):
            t = tag(stem)
            stat[t] = stat.get(t, 0) + 1
            if len(samples[t]) < 6:
                samples[t].append((qid, re.sub(r"\s+", " ", (stem or ""))[:90]))
            rows.append((t or None, qid))
    for k in ("作图", "实验", "计算", "科普", ""):
        print("%-4s %6d" % (k or "未分", stat.get(k, 0)))
    for k in ("作图", "实验", "计算", "科普"):
        print("\n--- %s 样本 ---" % k)
        for qid, s in samples[k]:
            print(" ", qid, s)
    if WRITE:
        c.executemany("UPDATE questions SET sub=? WHERE id=?", rows)
        c.commit()
        print("\n已写入:", c.execute(
            "SELECT coalesce(sub,'未分'), count(*) FROM questions q JOIN resources r ON r.id=q.resource_id "
            "WHERE r.subject='物理' AND q.qtype='solve' GROUP BY 1").fetchall())


main()

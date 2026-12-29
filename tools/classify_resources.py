#!/usr/bin/env python3
"""按严格路径/文件名规则补齐 resources 的 stage/grade/subject（P2-3）。

只填 NULL/空字段，不做猜测：学科须命中唯一学科词或唯一专属知识点词，
学段/年级须命中显式标记。干跑默认不写库，--apply 先整行备份再落盘并记日志。
"""
import argparse
import datetime
import json
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import config  # noqa: E402

DB = config.DB_PATH
BACKUP_DIR = os.path.join(ROOT, "data", "backup")

STAGES = ("小学", "初中", "高中")
GRADES = ("一年级", "二年级", "三年级", "四年级", "五年级", "六年级",
          "七年级", "八年级", "九年级", "高一", "高二", "高三")
GRADE_STAGE = {g: ("小学" if g.endswith("年级") and g[0] in "一二三四五六"
                   else "初中" if g.startswith("七") or g.startswith("八") or g.startswith("九")
                   else "高中") for g in GRADES}
SUBJECT_WORDS = [("语文", ("语文",)), ("数学", ("数学",)), ("英语", ("英语",)),
                 ("物理", ("物理",)), ("化学", ("化学",)), ("生物", ("生物",)),
                 ("历史", ("历史",)), ("道法", ("道法", "道德与法治", "思政", "政治")),
                 ("地理", ("地理",)), ("科学", ("科学",))]
# 仅在无显式学科词时使用；每词只归属一个学科，避免一词多义
TOPIC_SUBJ = {
    "数学": ("二次函数", "一次函数", "反比例函数", "勾股定理", "因式分解",
             "分式方程", "一元一次", "一元二次", "二元一次", "不等式组",
             "全等三角形", "相似三角形", "平行四边形", "二次函数", "二次根式",
             "锐角三角函数", "圆的性质", "垂径定理", "圆周角", "中位数", "众数",
             "轴对称", "平移与旋转", "有理数", "整式的加减", "压轴题"),
    "语文": ("文言文", "现代文阅读", "作文", "古诗词", "记叙文", "说明文", "议论文"),
    "英语": ("完形填空", "阅读理解", "书面表达", "语法填空", "英语真题"),
    "物理": ("牛顿定律", "欧姆定律", "电功率", "浮力", "杠杆平衡", "透镜成像"),
    "化学": ("化学方程式", "酸碱盐", "质量守恒定律", "元素周期表"),
    "生物": ("光合作用", "细胞结构", "遗传与变异", "生态系统"),
    "历史": ("鸦片战争", "辛亥革命", "抗日战争", "中国近代史"),
    "道法": ("道德与法治", "宪法", "民法典"),
    "地理": ("经纬网", "等高线", "气候类型", "板块构造"),
}


def classify(name, path):
    s = ((path or "") + " " + (name or "")).replace("\\", "/")
    subj = set()
    for k, words in SUBJECT_WORDS:
        if any(w in s for w in words):
            subj.add(k)
    if len(subj) == 1:
        s_subj = next(iter(subj))
    elif len(subj) > 1:
        # 多命中时用文件名优先，避免目录里「数学/语文」并列串味
        fn = name or ""
        fs = {k for k, words in SUBJECT_WORDS if any(w in fn for w in words)}
        s_subj = next(iter(fs)) if len(fs) == 1 else ""
    else:
        hits = [k for k, words in TOPIC_SUBJ.items() if any(w in s for w in words)]
        s_subj = hits[0] if len(hits) == 1 else ""

    # 学段：目录分段优先（避免文件名里「七年级」与目录「高中」冲突时误判）
    segs = [x.strip() for x in s.split("/") if x.strip()]
    s_stage = ""
    for seg in segs:
        if seg in STAGES:
            s_stage = seg
            break
    if not s_stage:
        st = {GRADE_STAGE[g] for g in GRADES if g in s}
        if len(st) == 1:
            s_stage = next(iter(st))

    g_hits = [g for g in GRADES if g in s]
    s_grade = ""
    if len(g_hits) == 1:
        s_grade = g_hits[0]
    elif len(g_hits) > 1:
        # 目录里的年级比文件名里的「七年级…」等文字更可信
        dg = [g for seg in segs for g in GRADES if g == seg]
        fg = [g for g in g_hits if g in (name or "")]
        s_grade = dg[0] if len(set(dg)) == 1 else (fg[0] if len(set(fg)) == 1 else "")
    if s_grade and s_stage and GRADE_STAGE[s_grade] != s_stage:
        # 目录学段与年级冲突（如「高中/七年级」为跨学段资料），保留目录学段，清年级
        s_grade = ""
    return s_stage or None, s_grade or None, s_subj or None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    conn = sqlite3.connect(DB, timeout=180)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=180000")
    rows = conn.execute("SELECT * FROM resources WHERE stage IS NULL OR stage='' "
                        "OR subject IS NULL OR subject='' OR grade IS NULL OR grade=''").fetchall()
    todo = []
    stat = {"stage": 0, "grade": 0, "subject": 0}
    for r in rows:
        st, gr, su = classify(r["name"], r["path"])
        upd = {}
        if st and not (r["stage"] or "").strip():
            upd["stage"] = st
        if gr and not (r["grade"] or "").strip():
            upd["grade"] = gr
        if su and not (r["subject"] or "").strip():
            upd["subject"] = su
        if upd:
            todo.append((r, upd))
            for k in upd:
                stat[k] += 1
    print("候选资源 %d / 总 %d；将补齐 stage %d、grade %d、subject %d"
          % (len(todo), len(rows), stat["stage"], stat["grade"], stat["subject"]))
    for r, upd in todo[:15]:
        print("  卷%-7d %s -> %s" % (r["id"], (r["name"] or "")[:52], upd))
    if not a.apply:
        conn.close()
        return
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    bak = os.path.join(BACKUP_DIR, "res_classify_%s.jsonl" % ts)
    with open(bak, "w", encoding="utf-8") as f:
        for r, _ in todo:
            f.write(json.dumps(dict(r), ensure_ascii=False) + "\n")
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r, upd in todo:
        sql = ",".join("%s=?" % k for k in upd)
        conn.execute("UPDATE resources SET %s WHERE id=?" % sql,
                     list(upd.values()) + [r["id"]])
        conn.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) "
                     "VALUES(?,?,?,?,?,?,?)",
                     (0, r["id"], "D670-RESCLS", "fix",
                      json.dumps(upd, ensure_ascii=False), 0, now))
    conn.commit()
    conn.close()
    print("已落盘 %d 卷，备份 %s" % (len(todo), bak))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""解析闸门 + 解析后对照检查（对应规则：先找到答案再入库、严格按题号、解析完与原卷对照）

用法：
  python gate_paper.py --rid 17501             # 解析前：答案闸门 + 题号连续性
  python gate_paper.py --rid 17501 --check     # 解析后：逐题与原卷对照，报差异原因
  python gate_paper.py --cat 模拟卷 --limit 50 # 批量体检（只看闸门结果）
"""
import argparse
import csv
import os
import re
import sqlite3
import time

import pymupdf

import parser as P
import map_paper as mp

DB = "data/app.db"
CJK = re.compile(r'[\u4e00-\u9fa5]')
ANY_ANS = re.compile(r'【\s*(答案|解析|分析|详解|点评|点睛)\s*】|故答案为|答案\s*[：:]')


def lines_of(doc):
    out = []
    for pno in range(doc.page_count):
        for (y0, y1, t, x0, x1) in mp.page_lines(doc[pno]):
            if t:
                out.append(t)
    return out


def answer_gate(path, name):
    """返回 (是否有答案, 依据, 答案标记数, 是否配套答案卷)"""
    doc = pymupdf.open(path)
    lines = lines_of(doc)
    doc.close()
    marks = sum(1 for t in lines if ANY_ANS.search(t))
    head = sum(1 for t in lines if re.match(r'^\s*(答案解析部分|答案解析|参考答案)', t))
    # 同目录同名答案卷
    sib = ''
    d = os.path.dirname(path)
    base = os.path.splitext(os.path.basename(path))[0]
    core = re.sub(r'(（解析版）|\(解析版\)|解析版|（原卷版）|\(原卷版\)|原卷版|及解析|含答案|答案)$', '', base)
    if os.path.isdir(d) and len(core) >= 6:
        for fn in os.listdir(d):
            if not fn.lower().endswith('.pdf') or fn == os.path.basename(path):
                continue
            if core[:12] in fn and ('答案' in fn or '解析' in fn):
                sib = fn
                break
    has = marks > 0 or head > 0 or bool(sib)
    why = []
    if head:
        why.append('答案区标题%d处' % head)
    if marks:
        why.append('答案标记%d处' % marks)
    if sib:
        why.append('配套答案卷')
    return has, '、'.join(why) or '未见答案', marks, sib


def number_gate(rid):
    """卷面题号 vs 题库题号：连续性、缺号、多号"""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    r = con.execute("SELECT path,name,question_count,answer_count FROM resources WHERE id=?", (rid,)).fetchone()
    if not r:
        return None
    qs = [x["seq"] for x in con.execute(
        "SELECT seq FROM questions WHERE resource_id=? ORDER BY seq", (rid,)).fetchall()]
    nums = []
    if r["path"] and os.path.exists(r["path"]):
        doc = pymupdf.open(r["path"])
        blocks = mp.build_blocks(doc)
        doc.close()
        nums = sorted(blocks)
    gap_q = []
    if qs:
        for i in range(1, max(qs) + 1):
            if i not in qs:
                gap_q.append(i)
    only_paper = [n for n in nums if n not in qs]
    only_bank = [n for n in qs if n not in nums] if nums else []
    return {"rid": rid, "name": r["name"], "seq": qs, "paper": nums,
            "gap_q": gap_q, "only_paper": only_paper, "only_bank": only_bank}


def check_pairs(rid):
    """解析后对照：逐题比对题库题干与卷面题块，输出覆盖率与差异原因"""
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    r = con.execute("SELECT path,name FROM resources WHERE id=?", (rid,)).fetchone()
    if not r or not r["path"] or not os.path.exists(r["path"]):
        print("源文件不存在"); return
    doc = pymupdf.open(r["path"])
    blocks = mp.build_blocks(doc)
    doc.close()
    qs = [dict(x) for x in con.execute(
        "SELECT id,seq,stem,options,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,)).fetchall()]
    pairs = mp.align(qs, blocks)
    ts = time.strftime("%Y%m%d_%H%M%S")
    path = "data/原卷对照_%d_%s.csv" % (rid, ts)
    f = open(path, "w", encoding="utf-8-sig", newline="")
    w = csv.writer(f)
    w.writerow(["题目ID", "题库seq", "卷面题号", "覆盖率", "题库字数", "卷面字数", "图", "差异原因"])
    bad = 0
    for q, n, cov in pairs:
        stem = q["stem"] or ""
        btxt = blocks[n]["text"] if n in blocks else ""
        nimg = len(re.findall(r'【(?:IMG|FIG):[^】]+】', stem))
        why = []
        if cov < 0.6:
            why.append("题干对不上")
        if '如图' in stem and nimg == 0:
            why.append("如图无图")
        if len(re.sub(r'\s', '', stem)) > 900:
            why.append("题干超长")
        if not (q["answer"] or "").strip():
            why.append("无答案")
        if not (q["analysis"] or "").strip():
            why.append("无解析")
        if why:
            bad += 1
        w.writerow([q["id"], q["seq"], n, "%.2f" % cov,
                    len(re.sub(r'\s', '', stem)), len(re.sub(r'\s', '', btxt)), nimg, "；".join(why)])
    f.close()
    print("对照完成：%d 题，%d 题有差异\n%s" % (len(pairs), bad, path))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rid", type=int)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--cat")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()

    if a.rid and a.check:
        check_pairs(a.rid)
        return
    if not a.rid:
        print("请给 --rid")
        return

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    r = con.execute("SELECT path,name FROM resources WHERE id=?", (a.rid,)).fetchone()
    if not r:
        print("没有这个资源"); return
    if not r["path"] or not os.path.exists(r["path"]):
        print("源文件不存在：%s" % r["path"]); return

    has, why, marks, sib = answer_gate(r["path"], r["name"])
    g = number_gate(a.rid)
    print("卷名：%s" % r["name"])
    print("答案闸门：%s（%s）" % ("通过，可入库" if has else "不通过，不得入组题库", why))
    if sib:
        print("  配套答案卷：%s" % sib)
    if g:
        print("题库题号：%s" % (str(g["seq"][:30]) + ("…" if len(g["seq"]) > 30 else "")))
        print("卷面题号：%s" % (str(g["paper"][:30]) + ("…" if len(g["paper"]) > 30 else "")))
        print("题库缺号：%s" % (g["gap_q"] or "无"))
        print("卷面有、题库没有：%s" % (g["only_paper"] or "无"))
        print("题库有、卷面没有：%s" % (g["only_bank"] or "无"))


if __name__ == "__main__":
    main()

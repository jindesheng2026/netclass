# -*- coding: utf-8 -*-
"""公式坏题重修（路线1）：先建「卷面题号 ↔ 题库题」映射，再按映射裁题面图。

思路：
  1. 逐页读卷面行，抓行首「N．」题号，切出「题块」(N, 页, y0, y1, 文本)；
  2. 把题库里该卷每道坏题的题干（汉字集合）与各题块比对，取覆盖率最高且唯一的题块；
  3. 覆盖率 ≥ 阈值才认，然后按题块边界裁 260dpi 图，替换题干为「40 字 + 【FIG:】」。
用法：
  python map_paper.py --limit 10 --dry          # 试跑，只出映射与裁图，不改库
  python map_paper.py --limit 200               # 正式跑前 200 卷（按坏题数排序）
  python map_paper.py --rid 16876
"""
import argparse
import csv
import json
import os
import re
import sqlite3
import time

import pymupdf

import symfont          # 符号字体私用区码位还原（D259）

DB = "data/app.db"
MED = "data/media"
RULES = [
    re.compile(r'===|[＝=]\s*[＝=]'),
    re.compile(r'[＝=]\s*[，。；、）]|[a-zA-Z]\s*[＝=]\s*$', re.M),
    re.compile(r'（\s*）\s*[的是为]|[a-zA-Z]\s*[＝=]\s*[（(]\s*[）)]'),
    re.compile(r'的值为\s*[，。．]|[＋+]\s*的值为'),
    re.compile(r'x1\s*[，,]\s*x²'),
]
MARK = re.compile(r'^(\d{1,3})\s*[．.、]\s*(\S.*)?$')
OPTA = re.compile(r'^A\s*[．.]\s*\S')
CJK = re.compile(r'[\u4e00-\u9fa5]')
PAGENO = re.compile(r'第\s*\d+\s*页|共\s*\d+\s*页|^\s*\d+\s*/\s*\d+\s*$')


def cjiset(s):
    return set(CJK.findall(s or ''))


def page_lines(pg):
    out = []
    for b in pg.get_text("dict")["blocks"]:
        if b.get("type") == 1:
            x0, y0, x1, y1 = b["bbox"]
            if (x1 - x0) < pg.rect.width * 0.85 and (y1 - y0) < 420:
                out.append((float(y0), float(y1), "", float(x0), float(x1)))
            continue
        for ln in b["lines"]:
            # span 级还原：Symbol 等字体取到的是 U+F0XX 私用区码位，
            # 拼行前先按 Symbol 标准表换回 ＋ − × ÷ √ ≤ ≥ 等真字符（D259）
            t = "".join(symfont.fix(s.get("font"), s["text"]) for s in ln["spans"]).strip()
            if not t or PAGENO.search(t):
                continue
            out.append((float(ln["bbox"][1]), float(ln["bbox"][3]), t,
                        float(ln["bbox"][0]), float(ln["bbox"][2])))
    out.sort(key=lambda z: z[0])
    return out


def build_blocks(doc):
    """返回 {题号: 题块}，同一题号只认最早出现的那页（题目区在答案区之前）。"""
    blocks = {}
    for pno in range(doc.page_count):
        pg = doc[pno]
        lines = page_lines(pg)
        marks = []
        for i, (y0, y1, t, x0, x1) in enumerate(lines):
            if not t:
                continue
            m = MARK.match(t)
            if m and float(y1) < pg.rect.height - 40:
                marks.append((i, int(m.group(1)), y0))
        for k, (i, n, y0) in enumerate(marks):
            if n in blocks:
                continue
            end_i = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
            y_end = marks[k + 1][2] if k + 1 < len(marks) else pg.rect.height - 46
            # 选择题：截到 A． 行
            for j in range(i + 1, end_i):
                if lines[j][2] and OPTA.match(lines[j][2]):
                    y_end = min(y_end, lines[j][0] - 2)
                    break
            body = [z for z in lines[i:end_i] if z[0] < y_end - 1]
            if not body:
                continue
            blocks[n] = {
                "pno": pno, "y0": y0, "y1": min(max(z[1] for z in body) + 6, y_end),
                "x0": max(18, min(z[3] for z in body) - 6),
                "x1": min(pg.rect.width - 14, max(z[4] for z in body) + 6),
                "text": "".join(z[2] for z in body),
            }
    return blocks


def align(questions, blocks):
    """顺序对齐：题库题按 seq 排序，与卷面题号排序做带空位的动态规划，返回 [(q, n, cov)]。"""
    A = questions
    B = sorted(blocks)
    m, n = len(A), len(B)
    S = [[0.0] * n for _ in range(m)]
    setsA = [cjiset(q["stem"]) for q in A]
    setsB = [cjiset(blocks[b]["text"]) for b in B]
    for i in range(m):
        for j in range(n):
            w = setsA[i]
            S[i][j] = (len(w & setsB[j]) / len(w)) if w else 0.0
    GAP = -0.30
    dp = [[0.0] * (n + 1) for _ in range(m + 1)]
    bk = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        dp[i][0] = dp[i - 1][0] + GAP; bk[i][0] = 1
    for j in range(1, n + 1):
        dp[0][j] = dp[0][j - 1] + GAP; bk[0][j] = 2
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cand = [(dp[i - 1][j - 1] + (S[i - 1][j - 1] - 0.35) * 2.0, 0),
                    (dp[i - 1][j] + GAP, 1),
                    (dp[i][j - 1] + GAP, 2)]
            cand.sort(reverse=True)
            dp[i][j] = cand[0][0]; bk[i][j] = cand[0][1]
    out = []
    i, j = m, n
    while i > 0 and j > 0:
        if bk[i][j] == 0:
            out.append((A[i - 1], B[j - 1], S[i - 1][j - 1]))
            i -= 1; j -= 1
        elif bk[i][j] == 1:
            i -= 1
        else:
            j -= 1
    return list(reversed(out))


def best_block(blocks, stem):
    want = cjiset(stem)
    if len(want) < 6:
        return None, 0.0, 0
    scored = []
    for n, b in blocks.items():
        have = cjiset(b["text"])
        if not have:
            continue
        cov = len(want & have) / len(want)
        scored.append((cov, n))
    scored.sort(reverse=True)
    if not scored:
        return None, 0.0, 0
    cov, n = scored[0]
    second = scored[1][0] if len(scored) > 1 else 0
    return n, cov, second


def preview_of(stem):
    t = re.sub(r'【[^】]*】', '', stem or '')
    t = re.sub(r'\s+', ' ', t).strip()[:40].rstrip('＝=，,、+＋-（(')
    return (t + "……") if len(t) >= 6 else "（题面见图）"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--rid", type=int)
    ap.add_argument("--mincov", type=float, default=0.30)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    sql = """SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,r.path,r.ext,r.name,r.category,r.stage,r.subject
             FROM questions q JOIN resources r ON r.id=q.resource_id
             WHERE r.ext='.pdf' AND r.category IN ('统考真题','模拟卷','单元测试','校考真题')"""
    params = []
    if a.rid:
        sql += " AND r.id=?"
        params.append(a.rid)
    rows = [r for r in con.execute(sql, params) if any(x.search(r["stem"] or "") for x in RULES)]
    per = {}
    for r in rows:
        per.setdefault(r["resource_id"], []).append(r)
    order = sorted(per.items(), key=lambda kv: -len(kv[1]))[a.offset:a.offset + a.limit]

    ts = time.strftime("%Y%m%d_%H%M%S")
    logf = "data/公式重修_映射_%s.csv" % ts
    f = open(logf, "w", encoding="utf-8-sig", newline="")
    w = csv.writer(f)
    w.writerow(["资源ID", "卷名", "类别", "题目ID", "题库题号", "卷面题号", "覆盖率", "次高", "状态", "图宽", "图高", "页码"])
    bak = open("data/backup/公式重修_映射_%s.jsonl" % ts, "w", encoding="utf-8")
    ok = fail = low = 0
    t0 = time.time()
    print("卷数 %d  坏题 %d" % (len(order), sum(len(v) for _, v in order)), flush=True)

    for rid, items in order:
        path = items[0]["path"]
        name = items[0]["name"] or ""
        if not path or not os.path.exists(path):
            for r in items:
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], "", "", "", "源文件不存在"])
                fail += 1
            continue
        try:
            doc = pymupdf.open(path)
        except Exception:
            for r in items:
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], "", "", "", "打不开"])
                fail += 1
            continue
        blocks = build_blocks(doc)
        if not blocks:
            for r in items:
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], "", "", "", "卷面无题号"])
                fail += 1
            continue
        os.makedirs(os.path.join(MED, str(rid)), exist_ok=True)
        allq = con.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,)).fetchall()
        pairs = align(allq, blocks)
        qmap = {}
        for q, n, cov in pairs:
            qmap[q["id"]] = (n, cov)
        used = {}
        for r in items:
            n, cov = qmap.get(r["id"], (None, 0.0))
            second = 0.0
            if n is None or cov < a.mincov:
                lvl = "低覆盖放弃" if n is not None else "无题块"
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], n or "", "%.2f" % cov, "%.2f" % second, lvl])
                low += 1
                continue
            if n in used and used[n] != r["id"]:
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], n, "%.2f" % cov, "%.2f" % second, "题块已被占用"])
                low += 1
                continue
            used[n] = r["id"]
            b = blocks[n]
            pg = doc[b["pno"]]
            rect = pymupdf.Rect(b["x0"], b["y0"] - 4, b["x1"], b["y1"])
            if rect.height < 24:
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], n, "%.2f" % cov, "%.2f" % second, "高度异常"])
                fail += 1
                continue
            fn = "fix_%d.png" % r["id"]
            pix = pg.get_pixmap(clip=rect, dpi=260)
            if a.dry:
                pix.save(os.path.join(MED, str(rid), "dry_" + fn))
                w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], n, "%.2f" % cov, "%.2f" % second, "试裁", pix.width, pix.height, b["pno"] + 1])
                ok += 1
                continue
            pix.save(os.path.join(MED, str(rid), fn))
            bak.write(json.dumps({"id": r["id"], "stem": r["stem"]}, ensure_ascii=False) + "\n")
            con.execute("UPDATE questions SET stem=?, cond_bad=0, cond_reason=NULL WHERE id=?",
                        (preview_of(r["stem"]) + "【FIG:%s】" % fn, r["id"]))
            w.writerow([rid, name, items[0]["category"], r["id"], r["seq"], n, "%.2f" % cov, "%.2f" % second, "已替换", pix.width, pix.height, b["pno"] + 1])
            ok += 1
        con.commit()
        doc.close()
        print("rid %-6d %-28s 坏题%3d 题块%3d │ 成 %d 弃 %d 败 %d │ %.0fs"
              % (rid, name[:28], len(items), len(blocks), ok, low, fail, time.time() - t0), flush=True)
    f.close()
    bak.close()
    print("完成：成 %d  弃 %d  败 %d\n明细 %s" % (ok, low, fail, logf))


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""题干丢失/公式打散的统一抢救：按卷面题号把整道题裁成图，题干换成「卷面文字 + 图」。

判据（只认这两种，别的一概不动）：
  · 空题干：去掉空白后 ≤2 字；
  · 打散：≥6 行，其中 ≥40% 的行只有 1~2 个字（PDF 文字层把公式拆成单字符）。
定位方式：
  1. 优先用「题干汉字集合 ↔ 题块汉字集合」覆盖率（align 保序 DP，和 map_paper 同一套）；
  2. 题干没有汉字可比时（真空白题），退化为「seq ↔ 卷面题号」直配，且要求该卷
     题号连续（同卷 ≥70% 的题能对上才启用）。
用法：
  python rescue_stem.py --rid 17501 --dry       # 只试裁，不改库
  python rescue_stem.py --limit 50              # 正式跑前 50 卷
  python rescue_stem.py                         # 全量
"""
import argparse
import csv
import json
import os
import re
import sqlite3
import time

import pymupdf

import map_paper as mp

DB = "data/app.db"
MED = "data/media"
CJK = re.compile(r'[\u4e00-\u9fa5]')
ANS = re.compile(r'^【\s*(答案|解析|分析|详解|点睛|点评|考点|专题)')


def build_blocks2(doc):
    """和 map_paper.build_blocks 一样切题块，但遇到【答案】【解析】【分析】就截止，
    只裁“题干 + 图形”，不把解析一起裁进来（解析版卷子尤其重要）。"""
    blocks = {}
    for pno in range(doc.page_count):
        pg = doc[pno]
        lines = mp.page_lines(pg)
        marks = []
        for i, (y0, y1, t, x0, x1) in enumerate(lines):
            if not t:
                continue
            m = mp.MARK.match(t)
            if m and float(y1) < pg.rect.height - 40:
                marks.append((i, int(m.group(1)), y0))
            elif marks and ANS.match(t):
                marks.append((i, None, y0))
        for k, (i, n, y0) in enumerate(marks):
            if n is None or n in blocks:
                continue
            end_i = marks[k + 1][0] if k + 1 < len(marks) else len(lines)
            y_end = marks[k + 1][2] if k + 1 < len(marks) else pg.rect.height - 46
            for j in range(i + 1, end_i):
                if lines[j][2] and mp.OPTA.match(lines[j][2]):
                    y_end = min(y_end, lines[j][0] - 2)
                    break
            body = [z for z in lines[i:end_i] if z[0] < y_end - 1]
            if not body:
                continue
            blocks[n] = {"pno": pno, "y0": y0,
                         "y1": min(max(z[1] for z in body) + 6, y_end),
                         "x0": max(18, min(z[3] for z in body) - 6),
                         "x1": min(pg.rect.width - 14, max(z[4] for z in body) + 6),
                         "text": "".join(z[2] for z in body)}
    # 关键：题块高度截到本页【答案】/【解析】行之上；解析版里答案那个大分式
    # 是图片块，它的上沿比答案行还高，所以还要避开“跨进答案行的图块”。
    for pno in range(doc.page_count):
        pg = doc[pno]
        lines = mp.page_lines(pg)
        ys = [y0 for (y0, y1, t, x0, x1) in lines if t and ANS.match(t)]
        if not ys:
            continue
        imgs = [(y0, y1) for (y0, y1, t, x0, x1) in lines if not t]
        for n, b in blocks.items():
            if b["pno"] != pno:
                continue
            for y in ys:
                if not (b["y0"] < y < b["y1"] + 4):
                    continue
                cut = y - 4
                for iy0, iy1 in imgs:
                    if iy0 < y <= iy1 + 2 and iy0 > b["y0"] + 6:
                        cut = min(cut, iy0 - 3)
                b["y1"] = min(b["y1"], cut)
    return blocks


def broken(s):
    s = s or ""
    t = s.strip()
    if len(re.sub(r'\s', '', t)) <= 2:
        return "空题干"
    lines = [x.strip() for x in t.split("\n") if x.strip()]
    if len(lines) >= 6:
        short = sum(1 for x in lines if len(x) <= 2)
        if short / float(len(lines)) >= 0.4:
            return "打散"
    return None


def clean_preview(text, n=120):
    """卷面文字做成题干摘要：压掉换行和零碎符号，保留汉字、数字、字母"""
    t = re.sub(r'\s+', '', text or '')
    t = re.sub(r'[\\/|]{2,}', '', t)
    t = t.strip('　 ．,，、；;：:')
    if len(t) <= n:
        return t
    return t[:n].rstrip('＝=+＋-−×÷（(、，,') + "……"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--rid", type=int)
    ap.add_argument("--mincov", type=float, default=0.45)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    sql = """SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,r.path,r.ext,r.name,r.category
             FROM questions q JOIN resources r ON r.id=q.resource_id
             WHERE r.ext='.pdf'"""
    params = []
    if a.rid:
        sql += " AND r.id=?"
        params.append(a.rid)
    cur = con.execute(sql, params)
    per = {}
    n_all = 0
    for r in cur:
        if broken(r["stem"]):
            per.setdefault(r["resource_id"], []).append(dict(r))
            n_all += 1
    order = sorted(per.items(), key=lambda kv: -len(kv[1]))
    if a.limit:
        order = order[:a.limit]

    ts = time.strftime("%Y%m%d_%H%M%S")
    logf = "data/题干抢救_%s.csv" % ts
    f = open(logf, "w", encoding="utf-8-sig", newline="")
    w = csv.writer(f)
    w.writerow(["资源ID", "卷名", "题目ID", "seq", "卷面题号", "覆盖率", "状态", "宽", "高", "页码"])
    bak = open("data/backup/题干抢救_%s.jsonl" % ts, "w", encoding="utf-8")
    ok = low = fail = 0
    t0 = time.time()
    print("候选 %d 题 / %d 卷（本次处理 %d 卷）" % (n_all, len(per), len(order)), flush=True)

    for rid, items in order:
        path = items[0]["path"]
        name = items[0]["name"] or ""
        if not path or not os.path.exists(path):
            for r in items:
                w.writerow([rid, name, r["id"], r["seq"], "", "", "源文件不存在"])
                fail += 1
            continue
        try:
            doc = pymupdf.open(path)
        except Exception:
            for r in items:
                w.writerow([rid, name, r["id"], r["seq"], "", "", "打不开"])
                fail += 1
            continue
        blocks = build_blocks2(doc)
        if not blocks:
            for r in items:
                w.writerow([rid, name, r["id"], r["seq"], "", "", "卷面无题号"])
                fail += 1
            doc.close()
            continue
        os.makedirs(os.path.join(MED, str(rid)), exist_ok=True)
        allq = [dict(x) for x in con.execute(
            "SELECT id,seq,stem FROM questions WHERE resource_id=? ORDER BY seq,id", (rid,)).fetchall()]
        pairs = mp.align(allq, blocks)
        qmap = {q["id"]: (n, cov) for q, n, cov in pairs}
        # seq→题号 直配只在整卷对得上时启用
        seq2n = {}
        hit = 0
        for q in allq:
            if q["seq"] in blocks:
                seq2n[q["id"]] = q["seq"]
                hit += 1
        seq_ok = allq and hit / float(len(allq)) >= 0.7
        used = {}
        for r in items:
            n, cov = qmap.get(r["id"], (None, 0.0))
            by = "覆盖"
            if (n is None or cov < a.mincov) and seq_ok and r["seq"] in blocks:
                n, cov, by = r["seq"], max(cov, 0.0), "题号直配"
            if n is None or (by == "覆盖" and cov < a.mincov):
                w.writerow([rid, name, r["id"], r["seq"], n or "", "%.2f" % cov, "定位失败"])
                low += 1
                continue
            if n in used and used[n] != r["id"]:
                w.writerow([rid, name, r["id"], r["seq"], n, "%.2f" % cov, "题块已被占用"])
                low += 1
                continue
            used[n] = r["id"]
            b = blocks[n]
            pg = doc[b["pno"]]
            rect = pymupdf.Rect(max(0, b["x0"] - 3), max(0, b["y0"] - 6),
                                 min(pg.rect.width - 6, b["x1"] + 30), b["y1"] - 5)
            if rect.height < 30 or rect.width < 80:
                w.writerow([rid, name, r["id"], r["seq"], n, "%.2f" % cov, "题块过小"])
                fail += 1
                continue
            fn = "stem_%d.png" % r["id"]
            pix = pg.get_pixmap(clip=rect, dpi=240)
            if a.dry:
                pix.save(os.path.join(MED, str(rid), "dry_" + fn))
                w.writerow([rid, name, r["id"], r["seq"], n, "%.2f" % cov, "试裁(%s)" % by,
                            pix.width, pix.height, b["pno"] + 1])
                ok += 1
                continue
            pix.save(os.path.join(MED, str(rid), fn))
            bak.write(json.dumps({"id": r["id"], "stem": r["stem"]}, ensure_ascii=False) + "\n")
            head = clean_preview(r["stem"], 60)
            if len(head) < 4:                      # 空题干才退回卷面文字
                head = clean_preview(b["text"]) or "（题面见图）"
            con.execute("UPDATE questions SET stem=?, cond_bad=0, cond_reason=NULL WHERE id=?",
                        (head + "【FIG:%s】" % fn, r["id"]))
            w.writerow([rid, name, r["id"], r["seq"], n, "%.2f" % cov, "已替换(%s)" % by,
                        pix.width, pix.height, b["pno"] + 1])
            ok += 1
        con.commit()
        doc.close()
        print("rid %-6d %-30s 候选%3d │ 成 %d 弃 %d 败 %d │ %.0fs"
              % (rid, name[:30], len(items), ok, low, fail, time.time() - t0), flush=True)
    f.close()
    bak.close()
    print("完成：成 %d  弃 %d  败 %d\n明细 %s" % (ok, low, fail, logf), flush=True)


if __name__ == "__main__":
    main()

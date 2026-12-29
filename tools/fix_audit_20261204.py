"""题库体检修复：答案段截断 / 整题答案判废 / images 补登记 / 卷头题号清洗。
用法：python tools/fix_audit_20261204.py          # 只统计
     python tools/fix_audit_20261204.py --apply   # 写库 + 留档
"""
import sqlite3, json, re, csv, datetime, sys, os

ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
OUT = os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv")

PAT = ["参考答案", "[参考答案]", "【参考答案】", "答案与解析", "【解析】", "【分析】", "【详解】", "答案：", "【答案】"]
STEM_WORDS = ["？", "?", "（）", "（ ）", "下列", "如图", "计算", "已知", "求", "选择", "填空", "判断",
              "________", "___", "填", "写出", "画出", "画一画", "比较", "连一连", "简便", "竖式", "脱式",
              "解方程", "化简", "因式分解", "改错", "列式", "解答", "说明理由", "证明"]
ANS_WORDS = ["（1分）", "（2分）", "（3分）", "（4分）", "答：", "答案", "考点", "分析："]
SECTION = re.compile(r"^\s*(一|二|三|四|五|六|七|八|九|十)、\s*(选择题|填空题|解答题|计算题|判断题|简答题|应用题|实验题|阅读题|文言文|作文)")
IMG = re.compile(r"【IMG:([^】]+)】")

APPLY = "--apply" in sys.argv


def norm_tail(s):
    s = s.rstrip()
    s = re.sub(r"[ \t]+\n", "\n", s)
    return s.strip()


def main():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = c.execute("select id, resource_id, qtype, stem, options, images, pickable from questions").fetchall()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    trunc, dead, imgfix, head = [], [], [], []

    for r in rows:
        s = r["stem"] or ""
        pos = min([s.find(p) for p in PAT if p in s], default=-1)
        if pos >= 0:
            head_txt = norm_tail(s[:pos])
            if len(head_txt) >= 15:
                a = sum(1 for k in ANS_WORDS if k in head_txt)
                b = sum(1 for k in STEM_WORDS if k in head_txt)
                # 有 2 个以上得分标记，或完全没有题干特征词（「？」「下列」「计算」这类），
                # 都按「这段本身是答案/评析」处理，不拿它当题干
                looks_ans = (a >= 2) or (b == 0)
                if looks_ans:
                    dead.append((r["id"], s, head_txt, "截断后仍是答案段", r["pickable"]))
                else:
                    trunc.append((r["id"], s, head_txt, "截断答案段", r["pickable"]))
            else:
                dead.append((r["id"], s, head_txt, "题干为答案段", r["pickable"]))

        # images 补登记
        opt = r["options"] or ""
        if "【IMG:" in opt:
            have_raw = []
            try:
                have_raw = json.loads(r["images"] or "[]")
            except Exception:
                pass
            have = set(have_raw)
            add = [os.path.basename(f) for f in IMG.findall(opt)]
            miss = []
            for f in add:
                png = re.sub(r"\.(wmf|emf)$", ".png", f, flags=re.I)
                if png not in have and f not in have and png not in miss:
                    miss.append(png)
            if miss:
                imgfix.append((r["id"], r["images"] or "[]", json.dumps(have_raw + miss, ensure_ascii=False), "选项图未登记", r["pickable"]))
        # 卷头/题号残留
        if s.strip().startswith(("．", ".", "·")) and len(s.strip()) > 2:
            n = s.strip()[1:].lstrip()
            if len(n) >= 8 and not n.startswith(("．", ".")):
                head.append((r["id"], s, n, "题号点残留", r["pickable"]))
        elif any(SECTION.match(l) for l in s.split("\n")) or "注意事项" in s:
            lines = [l for l in s.split("\n") if not SECTION.match(l)]
            n2 = "\n".join(lines)
            n2 = re.sub(r"[^\n]*注意事项[^\n]{0,90}\n?", "", n2).strip()
            if n2 and n2 != s.strip() and len(n2) >= 10:
                head.append((r["id"], s, n2, "卷头/分节标题残留", r["pickable"]))

    print("待截断 %d ｜ 待判废 %d ｜ 待补登记 %d ｜ 待清洗卷头 %d" % (len(trunc), len(dead), len(imgfix), len(head)))
    print()
    for tag, lst, k in (("截断", trunc, 2), ("判废", dead, 2), ("补图", imgfix, 2), ("卷头", head, 2)):
        print("--- %s 样本 ---" % tag)
        for x in lst[:3]:
            print("  #%s |%s| -> |%s|" % (x[0], (x[1] or "")[:56].replace("\n", " / "), (x[k] or "")[:56].replace("\n", " / ")))
    if not APPLY:
        print("\n[dry-run] 加 --apply 写库")
        return

    log = []
    for qid, old, new, why, pk in trunc:
        c.execute("update questions set stem=? where id=?", (new, qid))
        log.append([qid, why, old, new, pk, ts])
    for qid, old, new, why, pk in dead:
        c.execute("update questions set pickable=0, cond_reason=? where id=?", (why, qid))
        log.append([qid, why + "（判不合格）", old, "", pk, ts])
    for qid, old, new, why, pk in imgfix:
        c.execute("update questions set images=? where id=?", (new, qid))
        log.append([qid, why, old, new, pk, ts])
    for qid, old, new, why, pk in head:
        c.execute("update questions set stem=? where id=?", (new, qid))
        log.append([qid, why, old, new, pk, ts])
    c.commit()

    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "缺陷", "原值", "新值", "原pickable", "时间"])
        w.writerows(log)
    print("\n已写库 %d 条，留档 %s" % (len(log), OUT))


if __name__ == "__main__":
    main()

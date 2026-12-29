# -*- coding: utf-8 -*-
"""stem_next_q 1,448 分类：真串题（吞答案区/下一大题/下一题）vs 误报（材料综合/作文要求/评分细则/纯图）。
只读 dry，导出分类 CSV，不写库。"""
import csv, glob, re, sqlite3, collections, os

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"

# 真串题：答案区标题 / 答案字母序列 / 中文大题号+栏目 / 罗马大题号+栏目 / 数字题号吞新题干
ANS_TITLE = re.compile(r"(参考答案|答案及解析|语文答案|数学答案|英语答案|物理答案|化学答案|\[发散训练\]|\[中考巡礼\]|\[参考答案\]|\[解析\])")
ANS_SEQ = re.compile(r"(\d{1,2}[．.、]\s*[A-D√×]|(?:[A-D]\s*){4,})")
BIG_HEAD = re.compile(r"\n\s*[（(]?[一二三四五六七八九十]{1,3}[）)、.．]\s*[^\n]{0,18}(阅读|练习|拓展|训练|填空|选择|连线|句型|补全|改写|探究|综合|作文|完形|简答|计算|证明|解答)")
ROMAN_HEAD = re.compile(r"\n\s*(?:III|IV|V|VI|VII|VIII|IX|X{1,3})\s*[．.、]\s*[^\n]{0,18}")
NEXT_Q = re.compile(r"\n\s*(\d{1,3})\s*[．.、]\s*(?=[^\d\n])")

# 误报排除：作文要求 / 评分细则 / 纯图无文字
COMP_REQ = re.compile(r"(字数在?\s*\d|不少于\s*\d|文体不限|诗歌除外|校名|师生姓名|不得抄袭|套作|立意|补全题目|主题词|类文|百分制|评分标准|二类文|一类文|得分|卷面分)")
PURE_IMG = re.compile(r"^[\s【】IMGp0-9_\.／/\\]*$")


def classify(stem, seq, qtype):
    s = stem or ""
    tail = s[-160:]
    # 误报优先：作文要求 / 评分细则
    if COMP_REQ.search(tail):
        return "keep_req", "作文要求/评分细则"
    # 真串题特征
    if ANS_TITLE.search(s) or ANS_SEQ.search(tail):
        return "real_ans", "吞答案区/答案序列"
    if BIG_HEAD.search(s) or ROMAN_HEAD.search(s):
        return "real_next", "吞下一大题/栏目"
    # 数字题号（沿用 NEXT_Q）
    for m in NEXT_Q.finditer(s):
        if m.start() < 60:
            continue
        n = m.group(1)
        if str(n) == str(seq) or not (0 < int(n) <= 200):
            continue
        return "real_nextq", "吞第 %s 题" % n
    return "keep_material", "材料综合/小问合并"


def main():
    fs = sorted(glob.glob(os.path.join(EXP, "allscan_*_*.csv")))
    seen = {}
    for f in fs:
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if "stem_next_q" in r["flags"]:
                seen[r["qid"]] = r
    con = sqlite3.connect("file:%s?mode=ro" % DB, uri=True)
    sm = {r[0]: r[1] or "" for r in con.execute("SELECT id,subject FROM resources")}
    out = []
    stat = collections.Counter()
    pool = collections.Counter()
    for qid in seen:
        d = con.execute(
            "SELECT q.seq,q.qtype,q.stem,q.pickable,q.resource_id FROM questions q WHERE q.id=?",
            (qid,)).fetchone()
        if not d:
            continue
        seq, qtype, stem, pk, rid = d
        cls, reason = classify(stem, seq, qtype)
        stat[cls] += 1
        pool[cls] += 1 if pk == 1 else 0
        out.append({
            "qid": qid, "pool": pk, "subject": sm.get(rid, ""),
            "qtype": qtype, "seq": seq, "cls": cls, "reason": reason,
            "stem": (stem or "")[:300],
        })
    con.close()
    print("去重总数", len(out))
    for k in ("real_ans", "real_next", "real_nextq", "keep_req", "keep_material"):
        print("  %-14s 全 %4d  在池 %4d" % (k, stat[k], pool[k]))
    # 导出：真串题单独文件 + 全量分类台账
    real = [r for r in out if r["cls"].startswith("real")]
    kp = os.path.join(EXP, "nextq_real_20261217.csv")
    with open(kp, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(real)
    print("真串题清单", len(real), "->", kp)
    full = os.path.join(EXP, "nextq_all_classify_20261217.csv")
    with open(full, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    print("全量分类台账", len(out), "->", full)


if __name__ == "__main__":
    main()

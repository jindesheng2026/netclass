"""清理教辅机构的口号/板块标题残留在题干正文里的行。

这类文字是 PDF 页眉（"教思考，干货多，效率高"）或栏目标（"二、刻意练习"）
被解析器并进 stem 的，不是题目内容。只删整行匹配，不碰句中引用。

用法：
  python tools/clean_slogan_text.py           # 预览
  python tools/clean_slogan_text.py --apply
留档 data/export/机构口号_清理留档.csv
"""
import argparse, csv, json, os, re, sqlite3, datetime

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\export\机构口号_清理留档.csv"

SLOGANS = [
    re.compile(r"^\s*教思考\s*[，,]\s*干货多\s*[，,]\s*效率高\s*$"),
    re.compile(r"^\s*教思考\s*[，,\s]\s*传方法\s*[，,\s]\s*提分快\s*$"),
    re.compile(r"^\s*教思考\s+传方法\s+提分快\s*$"),
]
BLANK = re.compile(r"\n{3,}")
INLINE = re.compile(r"教思考\s*[，,]\s*干货多\s*[，,]\s*效率高")


def clean(text):
    if not text:
        return text, []
    kept, gone = [], []
    for line in text.split("\n"):
        if any(p.match(line) for p in SLOGANS):
            gone.append(line.strip())
            continue
        if INLINE.search(line):
            gone.append(INLINE.search(line).group(0))
            line = INLINE.sub(" ", line)
            line = re.sub(r"[ \t]{2,}", " ", line).strip()
            if not line:
                continue
        kept.append(line)
    if not gone:
        return text, []
    out = "\n".join(kept)
    out = BLANK.sub("\n\n", out).strip()
    return out, gone


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    rows = []
    for r in c.execute("SELECT id, resource_id, stem, analysis FROM questions "
                       "WHERE stem LIKE '%教思考%' OR analysis LIKE '%教思考%'"):
        ns, g1 = clean(r["stem"])
        na, g2 = clean(r["analysis"])
        if not g1 and not g2:
            continue
        rows.append([r["id"], r["resource_id"], r["stem"], ns, r["analysis"], na,
                     " | ".join(g1 + g2)])
        if a.apply:
            c.execute("UPDATE questions SET stem=?, analysis=? WHERE id=?", (ns, na, r["id"]))
    print("命中 %d 题%s" % (len(rows), "" if a.apply else "（预览，未写入）"))
    for x in rows[:5]:
        print("  #%s 删掉: %s" % (x[0], x[6]))
    if rows and a.apply:
        new = not os.path.exists(BAK)
        with open(BAK, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["question_id", "resource_id", "stem_原值", "stem_新值",
                            "analysis_原值", "analysis_新值", "删掉的行", "时间"])
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for x in rows:
                w.writerow(x + [ts])
        c.commit()
        print("已提交，留档", BAK)


if __name__ == "__main__":
    main()

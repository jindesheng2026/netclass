"""全库扫描机构标识/联系方式/营销水印文本（只读，不修改数据）"""
import sqlite3, re, json, sys, collections, time

DB = r"E:\jin\netclass\data\app.db"
OUT = r"E:\jin\netclass\data\export\机构标识扫描_命中明细.csv"

PATS = [
    ("教研室", re.compile(r"[\u4e00-\u9fa5]{2,10}教研室")),
    ("工作室", re.compile(r"[\u4e00-\u9fa5]{2,10}工作室")),
    ("教研组/中心", re.compile(r"[\u4e00-\u9fa5]{2,10}(教研组|教研中心|教研室|教学研究室)")),
    ("教育机构", re.compile(r"[\u4e00-\u9fa5]{2,12}(教育科技|教育集团|教育培训|文化传播|教辅中心|教育咨询)")),
    ("XX教育", re.compile(r"[\u4e00-\u9fa5]{2,8}教育(?=有限|科技|集团|咨询|培训|版权所有|整理|提供|编制|出品)")),
    ("资源站", re.compile(r"(学科网|菁优网|组卷网|21世纪教育网|中学学科网|中考网|高考网|无忧考网|百度文库|道客巴巴|豆丁网|莲山课件|第一课件|考试资料网|题库网)")),
    ("网址", re.compile(r"(https?://|www\.[A-Za-z0-9\-]+\.(?:com|cn|net|org|cc|top))", re.I)),
    ("邮箱", re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,6}")),
    ("QQ微信", re.compile(r"(?:QQ|qq|微信|weixin|WeChat)\s*[:：]?\s*[A-Za-z0-9_\-]{5,}")),
    ("手机号", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
    ("扫码引导", re.compile(r"(扫码|扫一扫|二维码|长按识别|关注公众号|加微信)")),
]

def main():
    c = sqlite3.connect(DB)
    c.text_factory = str
    cur = c.cursor()
    hit = collections.Counter()
    samples = collections.defaultdict(list)
    org_names = collections.Counter()
    rows_out = []
    t0 = time.time()
    n = 0
    cur.execute("SELECT id, resource_id, qtype, stem, options, analysis FROM questions")
    while True:
        batch = cur.fetchmany(4000)
        if not batch:
            break
        for qid, rid, qt, stem, opts, ana in batch:
            n += 1
            text = " ".join([stem or "", opts or "", ana or ""])
            if not text.strip():
                continue
            kinds = []
            for name, pat in PATS:
                m = pat.search(text)
                if m:
                    kinds.append(name)
                    if name in ("教研室", "工作室", "教研组/中心", "教育机构", "XX教育"):
                        org_names[m.group(0)] += 1
                    if len(samples[name]) < 5:
                        s = max(0, m.start() - 30)
                        samples[name].append("%s | #%s %s" % (m.group(0), qid, text[s:m.end() + 30].replace("\n", " ")))
            if kinds:
                for k in kinds:
                    hit[k] += 1
                if len(rows_out) < 200000:
                    rows_out.append([qid, rid, qt, "|".join(kinds), text[:300].replace("\n", " ")])
        if n % 200000 == 0:
            print("扫描 %d 题，用时 %.0fs" % (n, time.time() - t0), flush=True)
    print("总题数 %d，用时 %.0fs" % (n, time.time() - t0))
    print("\n== 分类命中 ==")
    for k, v in hit.most_common():
        print("%-10s %d" % (k, v))
    print("\n== 高频机构名 TOP30 ==")
    for k, v in org_names.most_common(30):
        print("%-28s %d" % (k, v))
    print("\n== 样例 ==")
    for k, vs in samples.items():
        print("[%s]" % k)
        for s in vs:
            print("   ", s[:160])
    import csv
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["question_id", "resource_id", "qtype", "命中类型", "文本片段"])
        w.writerows(rows_out)
    print("\n明细已写 %s（%d 行）" % (OUT, len(rows_out)))

if __name__ == "__main__":
    main()

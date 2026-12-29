"""清除题干/解析里的机构营销水印文本（只清纯推广内容，不动题目正文）。

规则（每条都可关闭）：
  W1  PDF 加密水印串 {#{QQ...}#}
  W2  推广引导句：更多资料/真题/资讯 + 微信/QQ/群/扫码
  W3  联系方式：微信/QQ/群/公众号 + 冒号 + 账号（含中文公众号名）
  W4  扫码引导：扫码关注/添加微信/长按识别
  W5  资源站名：全品高考网/学科网/菁优网/组卷网/莲山课件 等
  W6  出处标签：【出处：xxx】
  W7  机构出品戳：XX教育出品 / 乐心教育出品
用法：
  python tools/clean_watermark_text.py            # 预览
  python tools/clean_watermark_text.py --apply    # 执行（写留档 CSV）
"""
import argparse, csv, datetime, os, re, sqlite3

DB = r"E:\jin\netclass\data\app.db"
BAK = r"E:\jin\netclass\data\export\机构水印_文本清理留档.csv"

RULES = [
    ("W1-加密串", re.compile(r"\{#\{[A-Za-z0-9+/=\-]{16,}\}#\}")),
    ("W2-推广引导", re.compile(
        r"(?=[^\n]*(?:微信\s*[:：]|QQ\s*[:：]|公众号\s*[:：]|群\s*[:：]\s*\d{4,}|1[3-9]\d{9}))"
        r"(?:更多|获取|领取|免费下载)[^\n。；]{0,20}(?:资料|真题|试题|试卷|答案|资讯)[^\n]{0,120}")),
    ("W3-账号", re.compile(
        r"(?:微信号?|QQ群?|qq群?|群号|公众号)\s*[:：]\s*[\u4e00-\u9fa5A-Za-z0-9_\-]{2,30}")),
    ("W4-扫码引导", re.compile(r"(?:扫码|扫一扫|长按识别|扫描二维码)[^\n。；]{0,12}(?:关注|添加|进入|获取|下载)")),
    ("W5-资源站", re.compile(r"(?:全品高考网|全品中考网|学科网|菁优网|组卷网|21世纪教育网|莲山课件|第一课件网|无忧考网|考试资料网)")),
    ("W6-出处标签", re.compile(r"【出处[：:][^】]{0,20}】")),
    ("W7-机构出品", re.compile(r"[\u4e00-\u9fa5]{2,8}教育出品")),
    ("W8-招生电话", re.compile(r"(?:请加|加|联系|拨打)[^\n]{0,6}(?:微信|电话|老师|客服)[^\n]{0,8}1[3-9]\d{9}")),
    ("W9-加好友", re.compile(r"(?:请|可|欢迎)(?:加|添加|联系)[\u4e00-\u9fa5]{0,6}(?:老师|客服|助理|微信|QQ)")),
    ("W10-群号", re.compile(r"[\u4e00-\u9fa5A-Za-z]{0,14}(?:群|组)\s*[:：]\s*\d{5,}")),
    ("W11-官网水印", re.compile(r"官\s*网\s*[:：]\s*(?:h\s*t\s*t\s*p\s*s?\s*[:：]\s*/\s*/)?[^\n]{0,40}")),
]

def clean(text):
    hits = []
    out = text
    for name, pat in RULES:
        def repl(m):
            hits.append("%s:%s" % (name, m.group(0)[:40]))
            return ""
        out = pat.sub(repl, out)
    if hits:
        out = re.sub(r"[ \t]{2,}", " ", out)
        out = re.sub(r"\n{3,}", "\n\n", out)
        out = re.sub(r"^[ \t]+$", "", out, flags=re.M)
        out = out.strip()
    return out, hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    cur = c.execute("SELECT id, resource_id, stem, options, analysis FROM questions")
    rows, n, kinds = [], 0, {}
    while True:
        batch = cur.fetchmany(5000)
        if not batch:
            break
        for r in batch:
            n += 1
            changed = {}
            for field in ("stem", "options", "analysis"):
                src = r[field] or ""
                if not src:
                    continue
                new, hits = clean(src)
                if hits:
                    changed[field] = (src, new, hits)
                    for h in hits:
                        k = h.split(":")[0]
                        kinds[k] = kinds.get(k, 0) + 1
            if changed:
                rows.append((r["id"], r["resource_id"], changed))
                if a.apply:
                    sets, args = [], []
                    for f, (old, new, _h) in changed.items():
                        sets.append("%s=?" % f)
                        args.append(new)
                    args.append(r["id"])
                    c.execute("UPDATE questions SET %s WHERE id=?" % ",".join(sets), args)
            if a.limit and len(rows) >= a.limit:
                break
        if a.limit and len(rows) >= a.limit:
            break
    print("扫描 %d 题，命中 %d 题" % (n, len(rows)))
    for k, v in sorted(kinds.items()):
        print("   %-12s %d 处" % (k, v))
    print("\n样例（前 12 题）：")
    for qid, rid, ch in rows[:12]:
        for f, (old, new, hits) in ch.items():
            print("  #%s %s 删除→ %s" % (qid, f, " | ".join(hits)[:120]))
            print("     旧: %s" % old[:120].replace("\n", " "))
            print("     新: %s" % new[:120].replace("\n", " "))
    if a.apply and rows:
        newfile = not os.path.exists(BAK)
        with open(BAK, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if newfile:
                w.writerow(["question_id", "resource_id", "字段", "原值", "新值", "删除片段", "时间"])
            ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for qid, rid, ch in rows:
                for field, (old, new, hits) in ch.items():
                    w.writerow([qid, rid, field, old, new, "|".join(hits), ts])
        c.commit()
        print("\n已提交，留档:", BAK)
    else:
        print("\n预览模式，未写入")

if __name__ == "__main__":
    main()

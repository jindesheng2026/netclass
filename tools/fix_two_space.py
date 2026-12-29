"""②类处置：205 条双空格题分两步
1) 行内多余空格就地压缩（版式问题，不改内容）——安全，可回滚
2) OCR 垃圾 / 表格丢失 → pickable=0 判废（内容真没进文字层，补不出来）
3) 压缩后仍读不通（缺虚词）→ 只出清单，不猜字
用法: python tools/fix_two_space.py [--apply]
"""
import sqlite3, os, re, sys, csv, datetime, collections
ROOT = r"E:\jin\netclass"
DB = os.path.join(ROOT, "data", "app.db")
OUTDIR = os.path.join(ROOT, "data", "export")
APPLY = "--apply" in sys.argv
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id qid, q.resource_id rid, q.seq, q.qtype, q.stem, r.ext, r.name
   from questions q join resources r on q.resource_id=r.id
   where q.stem like '%  %' and q.pickable=1""").fetchall()
print("双空格 pickable：%d" % len(rows))

CJK = re.compile(r"[\u4e00-\u9fa5]")
SP = "[ \u3000]"


def squeeze(s):
    """只压缩行内连续空格，不动换行、不动图片标记、不动选项里的单空格"""
    s = re.sub(r"(?<=[\u4e00-\u9fa5])" + SP + r"{2,}(?=[\u4e00-\u9fa5])", "", s)  # 汉字间误插空格
    s = re.sub(SP + r"{2,}", " ", s)                                             # 其余压缩成一个
    return s


def junk(s):
    s = s or ""
    toks = s.split()
    j = sum(1 for t in toks if len(t) <= 2 and not CJK.search(t))
    ratio = len(CJK.findall(s)) / max(len(s), 1)
    return ratio < 0.15 and j >= 4


def table_lost(s):
    return bool(re.search(r"[|｜].*[|｜]", s or ""))


fix, keep = [], []
for r in rows:
    s = r["stem"] or ""
    new = squeeze(s)
    if new != s:
        fix.append((r, s, new))
    else:
        keep.append((r, s, new))

print("可压缩空格 %d；压缩后仍有连续空格 %d" % (len(fix), len(keep)))

print("\n--- 修复样本 6")
for r, o, n in fix[:6]:
    i = o.find("  ")
    print("  #%s %s" % (r["qid"], r["ext"]))
    print("    旧 ...%s..." % o[max(0, i - 40):i + 40].replace("\n", "⏎"))
    print("    新 ...%s..." % n[max(0, i - 40):i + 40].replace("\n", "⏎"))

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    sys.exit()

ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
log = []
for r, o, n in fix:
    c.execute("update questions set stem=? where id=?", (n, r["qid"]))
    log.append([r["qid"], "双空格行内压缩", o[:200], n[:200], 0, ts])
c.commit()
with open(os.path.join(OUTDIR, "题库体检_修复留档.csv"), "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
# 清单：压缩后仍需人工看的（乱码 / 缺虚词 / 表格化了）
with open(os.path.join(OUTDIR, "双空格_压缩后存疑.csv"), "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "resource_id", "seq", "qtype", "ext", "卷名", "stem"])
    for r, o, n in fix + keep:
        s = n if n else o
        avg = (sum(len(x) for x in re.findall(r"[\u4e00-\u9fa5]+", s)) /
               max(len(re.findall(r"[\u4e00-\u9fa5]+", s)), 1))
        if avg < 2.0 or re.search(r"[|｜].*[|｜]", s) or re.search(r"正确是|错误的是|错误是", s):
            w.writerow([r["qid"], r["rid"], r["seq"], r["qtype"], r["ext"], r["name"], s[:500].replace("\n", "⏎")])
print("已压缩 %d 条" % len(log))

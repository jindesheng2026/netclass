"""②类：双空格 205 题回原卷定位重取题干，先 dry-run 对照。
用法: python tools/_fix_two_space.py [--apply]
原则：只用原卷同位置的原文重建，原文本身就没有的（公式图/OCR 垃圾）不动，交给判废。
"""
import sqlite3, os, re, sys, difflib, collections
ROOT = r"E:\jin\netclass"
os.chdir(ROOT); sys.path.insert(0, ROOT)
DB = os.path.join(ROOT, "data", "app.db")
APPLY = "--apply" in sys.argv
import textkit

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = c.execute("""select q.id qid, q.resource_id rid, q.seq, q.qtype, q.stem, q.options,
   r.ext, r.name, r.path from questions q join resources r on q.resource_id=r.id
   where q.stem like '%  %' and q.pickable=1""").fetchall()
print("双空格 pickable 题：%d 条" % len(rows))

HF = re.compile(r"^\s*(中考|初一|初二|初三|七年级|八年级|九年级|高一|高二|高三)[^\n]{0,12}$")
JUNK_HF = re.compile(r"^\s*(初一数学|初二数学|初三数学|初一|初二|初三)\s*$")

texts = {}

def get_text(r):
    rid = r["rid"]
    if rid in texts:
        return texts[rid]
    t = None
    try:
        if r["ext"] == ".pdf":
            lines, _ = textkit.extract_pdf(r["path"])
        else:  # .docx / .doc 都走 extract_doc（.doc 内部会转换）
            lines, _ = textkit.extract_doc(r["path"], cache_dir=os.path.join(ROOT, "data", "_doc_cache"))
        t = "\n".join(x if isinstance(x, str) else str(x) for x in lines)
    except Exception as e:
        print("  取文失败 #%s %s" % (rid, str(e)[:60]))
    texts[rid] = t or ""
    return texts[rid]


def clean_block(s):
    s = s.replace("\u3000", " ")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "", s)          # 版式换行直接拼回
    s = re.sub(r" {2,}", " ", s)
    return s.strip()


NEXT_Q = re.compile(r"(?m)^\s*\d{1,3}\s*[．.、]")
KEY = re.compile(r"参考答案|答案与解析|【答案】")


def refetch(r):
    """在原卷题干区找这道题，返回重建后的题干"""
    t = get_text(r)
    if not t:
        return None, "无全文"
    m = KEY.search(t)
    body = t[:m.start()] if m else t          # 只看题干区，避开答案区的重复题干
    stem = r["stem"] or ""
    anchor = re.sub(r"[\s\u3000]+", "", stem)[:14]
    if len(anchor) < 8:
        return None, "锚点太短"
    # 在去空白文本里定位锚点
    flat = re.sub(r"[\s\u3000]+", "", body)
    i = flat.find(anchor)
    if i < 0:
        return None, "锚点未命中"
    # 回映射到原文位置
    cnt, start = 0, 0
    for j, ch in enumerate(body):
        if not ch.isspace():
            if cnt == i:
                start = j
                break
            cnt += 1
    seg = body[start:start + 1500]
    m2 = NEXT_Q.search(seg, 20)
    if m2:
        seg = seg[:m2.start()]
    new = clean_block(seg)
    # 去掉混进来的卷眉行
    new = JUNK_HF.sub("", new).strip()
    return new, "ok"


fix, keep = [], []
for r in rows:
    new, why = refetch(r)
    old = (r["stem"] or "").strip()
    if not new:
        keep.append((r, why))
        continue
    if "  " in new:
        keep.append((r, "原文仍双空格"))
        continue
    # 长度差异太大说明截多了
    if len(new) < len(old) * 0.6 or len(new) > len(old) * 2.2 + 40:
        keep.append((r, "长度异常 %d->%d" % (len(old), len(new))))
        continue
    sim = difflib.SequenceMatcher(None, re.sub(r"\s+", "", old), re.sub(r"\s+", "", new)).ratio()
    if sim < 0.72:
        keep.append((r, "相似度低 %.2f" % sim))
        continue
    fix.append((r, old, new, sim))

print("\n可重建 %d 条；保留 %d 条 %s" % (len(fix), len(keep), collections.Counter(k[1][:6] for k in keep).most_common()))
for r, old, new, sim in fix[:14]:
    print("\n#%s seq=%s %s sim=%.2f" % (r["qid"], r["seq"], r["ext"], sim))
    print("  旧: %s" % old.replace("\n", "⏎")[:150])
    print("  新: %s" % new.replace("\n", "⏎")[:150])

if not APPLY:
    print("\n[dry-run] 加 --apply 写入")
    sys.exit()

import datetime, csv
ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
OUT = os.path.join(ROOT, "data", "export", "题库体检_修复留档.csv")
log = []
for r, old, new, sim in fix:
    c.execute("update questions set stem=? where id=?", (new, r["qid"]))
    log.append([r["qid"], "双空格回原卷重建题干(sim=%.2f)" % sim, old[:200], new[:200], 0, ts])
c.commit()
with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
    csv.writer(f).writerows(log)
print("已修 %d 条 -> %s" % (len(log), OUT))

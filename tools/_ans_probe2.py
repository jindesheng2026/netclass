"""空答案题涉及资源的扩展名分布 + 抽 12 卷看答案段是否可对齐。"""
import sqlite3, collections, os, re, random

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
rows = c.execute("""select q.id, q.resource_id, q.seq from questions q
  where q.cond_reason='答案误抓题干，已清空待补' and trim(coalesce(q.answer,''))=''""").fetchall()
rids = list({r[1] for r in rows})

info = {}
for rid, path, ext in c.execute("select id, path, ext from resources"):
    if rid in set(rids):
        info[rid] = (path, (ext or "").lower())
print("卷 %d，扩展名分布：%s" % (len(info), collections.Counter(e for _, e in info.values()).most_common()))

try:
    import fitz
    print("PyMuPDF 可用")
except ImportError:
    fitz = None
    print("PyMuPDF 缺失")

try:
    import docx
except ImportError:
    docx = None


def text_of(path, ext):
    if ext == ".pdf" and fitz:
        d = fitz.open(path)
        return "\n".join(p.get_text() for p in d)[:200000]
    if ext == ".docx" and docx:
        d = docx.Document(path)
        return "\n".join(p.text for p in d.paragraphs)
    return None


random.seed(11)
sample = random.sample([k for k, v in info.items() if v[1] in (".pdf", ".docx")], 12) if info else []
for rid in sample:
    path, ext = info[rid]
    t = text_of(path, ext)
    if t is None:
        print("\n#%s %s 无法读取" % (rid, ext)); continue
    m = re.search(r"参考答案|答案与解析|【答案】", t)
    print("\n#%s %s 字数%d 锚点=%s" % (rid, ext, len(t), bool(m)))
    if m:
        seg = t[m.start():m.start() + 220].replace("\n", " ")
        print("   >>", seg)

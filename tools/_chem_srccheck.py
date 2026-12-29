# -*- coding: utf-8 -*-
import sys, os, re, zipfile, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row

def docx_text(p):
    with zipfile.ZipFile(p) as z:
        xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = re.sub(r"<[^>]+>", "", xml)
    return xml

def pdf_text(p, pages=6):
    try:
        import fitz
        d = fitz.open(p); t = []
        for i in range(min(pages, d.page_count)):
            t.append(d[i].get_text())
        return "\n".join(t)
    except Exception as e:
        return "ERR:" + str(e)

for rid in (738609, 13533, 13511, 13513):
    r = c.execute("SELECT id,name,path,ext,text_len FROM resources WHERE id=?", (rid,)).fetchone()
    p = r["path"]; print(f"\n[{rid}] {r['name'][:44]} ext={r['ext']} 库内文本{r['text_len']}字")
    print("   path 存在:", os.path.exists(p))
    if not os.path.exists(p):
        continue
    ext = (r["ext"] or "").lower()
    try:
        if ext in (".docx",):
            t = docx_text(p)
        elif ext in (".pdf",):
            t = pdf_text(p)
        else:
            t = open(p, "rb").read(400000).decode("utf-8", "ignore")
        t = re.sub(r"\s+", " ", t)
        print("   文本长度:", len(t))
        for kw in ("参考答案", "答案与解析", "【答案】", "解析", "答案"):
            idx = [m.start() for m in re.finditer(kw, t)][:3]
            print(f"   「{kw}」出现位置: {idx}")
        # 截一段含答案的上下文
        i = t.find("参考答案")
        if i < 0: i = t.find("答案")
        if i >= 0:
            print("   上下文:", t[max(0,i-60):i+160])
    except Exception as e:
        print("   读取失败:", e)

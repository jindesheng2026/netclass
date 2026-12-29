# -*- coding: utf-8 -*-
"""工艺流程+科普阅读 无答案卷：源文件到底有没有答案（只读扫描）"""
import sys, os, re, zipfile, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row

rows = c.execute("""SELECT r.id, r.name, r.path, r.ext, COUNT(q.id) AS n
                    FROM questions q JOIN resources r ON r.id=q.resource_id
                    WHERE r.subject='化学' AND q.qtype='solve' AND r.stage='初中'
                    AND q.sub IN ('工艺流程','科普阅读') AND q.has_answer=0
                    AND q.pickable=1 AND COALESCE(trim(r.dup_of),'')=''
                    AND COALESCE(r.quality,0)>=45
                    GROUP BY r.id ORDER BY n DESC""").fetchall()
print("待判卷数:", len(rows))
exts = collections.Counter((r["ext"] or "?").lower() for r in rows)
print("扩展名分布:", dict(exts))

KW = re.compile(r"【答案】|参考答案|答案与解析|【详解】|答案：|答案\)")

def text_of(p, ext, limit_pages=40):
    if ext == ".docx":
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        return re.sub(r"<[^>]+>", "", xml)
    if ext == ".pdf":
        import pymupdf
        d = pymupdf.open(p); t = []
        for i in range(min(limit_pages, d.page_count)):
            t.append(d[i].get_text())
        return "\n".join(t)
    return None

stat = collections.Counter(); hit = []; miss = []; skip = []
for r in rows:
    p = r["path"]; ext = (r["ext"] or "").lower()
    if ext not in (".docx", ".pdf"):
        stat["待判(老格式)"] += 1; skip.append((r["id"], r["n"], r["name"])); continue
    if not os.path.exists(p):
        stat["文件缺失"] += 1; continue
    try:
        t = text_of(p, ext)
        if t is None:
            stat["待判(老格式)"] += 1; continue
        if KW.search(t):
            stat["源文件有答案"] += 1; hit.append((r["id"], r["n"], r["name"]))
        else:
            stat["源文件无答案"] += 1; miss.append((r["id"], r["n"], r["name"]))
    except Exception as e:
        stat["读取失败"] += 1
print("\n判定结果:", dict(stat))
print(f"\n有答案的卷 {len(hit)} 份，合计可补 {sum(x[1] for x in hit)} 条：")
for i, n, nm in hit[:12]:
    print(f"   {i} [{n}条] {nm[:52]}")
print(f"\n无答案的卷 {len(miss)} 份：")
for i, n, nm in miss[:6]:
    print(f"   {i} [{n}条] {nm[:52]}")
print(f"\n老格式待判 {len(skip)} 份：")
for i, n, nm in skip[:6]:
    print(f"   {i} [{n}条] {nm[:52]}")

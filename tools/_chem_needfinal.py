# -*- coding: utf-8 -*-
"""汇总：工艺流程/科普阅读 无答案候补里，源文件确实带答案的有多少（分科 + 明细）"""
import sys, os, re, csv, zipfile, sqlite3, collections
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT r.id, r.name, r.path, r.ext, r.question_count, COALESCE(r.quality,0) AS qua
                    FROM resources r
                    WHERE r.subject='化学' AND r.stage='初中'
                    AND EXISTS(SELECT 1 FROM questions q WHERE q.resource_id=r.id AND q.qtype='solve'
                               AND q.sub IN ('工艺流程','科普阅读') AND q.has_answer=0 AND q.pickable=1)
                    AND COALESCE(trim(r.dup_of),'')='' AND COALESCE(r.quality,0)>=45
                    GROUP BY r.id ORDER BY r.id""").fetchall()

KW16 = [k.encode("utf-16-le") for k in ("【答案】","参考答案","答案与解析","【详解】")]
KWRE = re.compile(r"【答案】|参考答案|答案与解析|【详解】|答案：")

def probe(p, ext):
    """返回 (有答案?, 答案标记数, 方式)"""
    if ext == ".docx":
        with zipfile.ZipFile(p) as z: t = re.sub(r"<[^>]+>","",z.read("word/document.xml").decode("utf-8","ignore"))
        n = len(KWRE.findall(t)); return (n>0, n, "docx文本")
    if ext == ".pdf":
        import pymupdf
        d = pymupdf.open(p); t = "\n".join(d[i].get_text() for i in range(min(60,d.page_count)))
        n = len(KWRE.findall(t)); return (n>0, n, "pdf文本")
    b = open(p,"rb").read(); n = sum(b.count(x) for x in KW16)
    return (n>0, n, "doc字节")

out = []; agg = collections.Counter(); cnt = collections.Counter()
for r in rows:
    p = r["path"]; ext = (r["ext"] or "").lower()
    if not os.path.exists(p): continue
    try:
        ok, n, way = probe(p, ext)
    except Exception:
        continue
    qs = c.execute("""SELECT sub, COUNT(*) FROM questions WHERE resource_id=? AND qtype='solve'
                      AND sub IN ('工艺流程','科普阅读') AND has_answer=0 AND pickable=1 GROUP BY sub""",(r["id"],)).fetchall()
    d = dict(qs)
    if ok:
        cnt["卷"] += 1
        for s,v in d.items(): cnt[s] += v
        # 标记数 vs 题数：>=题数视为逐题带答案（易对齐），否则答案集中（需按题号对齐）
        tot = sum(d.values())
        style = "逐题带答案" if n >= tot else ("答案集中/附录" if n < tot else "?")
        out.append([r["id"], r["name"], ext, r["question_count"], r["qua"], d.get("工艺流程",0), d.get("科普阅读",0), n, style])
print("源文件带答案的卷:", cnt["卷"], "份")
print("  其中 工艺流程 可补:", cnt["工艺流程"], "条 → 池 138 可达", 138+cnt["工艺流程"])
print("  其中 科普阅读 可补:", cnt["科普阅读"], "条 → 池 205 可达", 205+cnt["科普阅读"])
sty = collections.Counter(x[8] for x in out)
print("  答案形态:", dict(sty), "｜逐题带答案可补条数:", sum(x[5]+x[6] for x in out if x[8]=="逐题带答案"))
print()
print("逐题带答案（可直接重解析，低风险）Top:")
for x in sorted([y for y in out if y[8]=="逐题带答案"], key=lambda y:-(y[5]+y[6]))[:10]:
    print(f"   {x[0]} 工艺{x[5]}/科普{x[6]} 标记{x[7]} | {x[1][:44]}")
p = r"E:\jin\netclass\data\export\化学薄弱类_可补答案候选_20261206.csv"
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["资源ID","资源名","格式","卷总题数","质量分","工艺流程待补","科普阅读待补","答案标记数","答案形态"])
    for x in sorted(out, key=lambda y:-(y[5]+y[6])): w.writerow(x)
print("\nCSV:", p, len(out), "行")

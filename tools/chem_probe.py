"""初中化学试卷预检：抽样看文字量 / 是否扫描 / 有没有答案段，不入库。"""
import os, sys, re, random, json
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")

ROOT = r"E:\BaiduNetdiskDownload\初中整理266"
PAPER = re.compile(r"试卷|测试|单元|期中|期末|月考|模拟|真题|联考|质检|一模|二模|学业水平")
SKIP = re.compile(r"答题卡|知识梳理|知识清单|知识点|讲义|学案|教案|复习提纲|思维导图|必刷题|一遍过|五三|教材全解|整书|课件|答案\.pdf$")
ANS = re.compile(r"参考答案|答案与解析|【答案】|答案：")

cands = []
for r, ds, fs in os.walk(ROOT):
    if "化学" not in r and "化学" not in os.path.basename(r):
        pass
    for f in fs:
        if not f.lower().endswith((".pdf", ".docx")):
            continue
        p = os.path.join(r, f)
        if "化学" not in p:
            continue
        if not PAPER.search(f) or SKIP.search(f):
            continue
        cands.append(p)

print("化学试卷候选 %d 份" % len(cands))
random.seed(2026)

def probe_pdf(p):
    import fitz
    try:
        d = fitz.open(p)
    except Exception as e:
        return {"err": str(e)[:60]}
    n = d.page_count
    txt = []
    for i in range(n):
        txt.append(d[i].get_text())
        if sum(len(x) for x in txt) > 200000:
            break
    t = "\n".join(txt)
    return {"pages": n, "chars": len(t), "ans": bool(ANS.search(t)),
            "head": t[:120].replace("\n", " ")}


def probe_docx(p):
    import docx
    try:
        d = docx.Document(p)
    except Exception as e:
        return {"err": str(e)[:60]}
    t = "\n".join(x.text for x in d.paragraphs)
    for tb in d.tables:
        for row in tb.rows:
            for cell in row.cells:
                t += "\n" + cell.text
    return {"pages": 0, "chars": len(t), "ans": bool(ANS.search(t)),
            "head": t[:120].replace("\n", " ")}

sample = random.sample(cands, min(30, len(cands)))
rows = []
for p in sample:
    info = probe_pdf(p) if p.lower().endswith(".pdf") else probe_docx(p)
    info["path"] = p.replace(ROOT, "")
    info["kb"] = int(os.path.getsize(p) / 1024)
    rows.append(info)
    flag = "扫描" if info.get("chars", 0) < 300 else ("无答案" if not info.get("ans") else "OK")
    print("%-6s %5dKB p=%-3s c=%-6d ans=%-5s %s" %
          (flag, info["kb"], info.get("pages", 0), info.get("chars", 0), info.get("ans"), info["path"][-60:]))
json.dump(rows, open(r"data/chem_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ok = [r for r in rows if r.get("chars", 0) >= 300 and r.get("ans")]
print("\n合格(有文字层+有答案) %d / %d" % (len(ok), len(rows)))

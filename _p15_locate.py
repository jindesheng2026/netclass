import fitz
p = r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级下册\七下数学\旧版\翼教版\【翼教】七下数学期末专题复习-25春\【专题训练】01二元一次方程组.pdf"
doc = fitz.open(p)
print("pages", len(doc))
for i, page in enumerate(doc):
    t = page.get_text()
    if "b =1" in t.replace(" ","") or "b=1" in t.replace(" ","") or ("a" in t and "2x" in t and "ay" in t):
        print("page", i+1, [l for l in t.splitlines() if "a" in l and ("b" in l or "x" in l)][:8])

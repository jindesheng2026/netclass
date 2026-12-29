import pymupdf as fitz, re, json, sys
sys.path.insert(0,r"E:\jin\netclass")
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
for i in range(9,35):
    t=d[i].get_text("text", sort=True)
    if "括号内" in t or "9y" in re.sub(r"\s","",t):
        print("="*30,"p%d"%(i+1)); print(t[:900]); break

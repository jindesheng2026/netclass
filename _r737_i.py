import pymupdf as fitz, re, json
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
sol="".join(d[i].get_text() for i in range(9,35))
MK=re.compile(r"基础过关练|拓展培优练|题型[一二三四五六七八九十]")
ms=list(MK.finditer(sol))
blocks=[]
for i,m in enumerate(ms):
    e=ms[i+1].start() if i+1<len(ms) else len(sol)
    blocks.append((m.group(), sol[m.end():e]))
print("解析版块数", len(blocks), [b[0] for b in blocks])
ans=[]; anl=[]
for name,bt in blocks:
    # 块内按题号从 1 递增切
    cur=[]; expect=1
    for m in re.finditer(r"\n\s*(\d{1,2})．", bt):
        if int(m.group(1))==expect: cur.append((m.start(),m.end())); expect+=1
    for k in range(len(cur)):
        s=cur[k][1]; e=cur[k+1][0] if k+1<len(cur) else len(bt)
        seg=bt[s:e]
        m=re.search(r"【答案】(.{1,80}?)(?=【分析】|【详解】|【点评】|\n题型|\n基础|\n拓展|$)", re.sub(r"[ \t]+","",seg), re.S)
        a=m.group(1).strip() if m else ""
        i2=seg.find("【分析】")
        if i2<0: i2=seg.find("【详解】")
        an=seg[i2:] if i2>=0 else ""
        ans.append((name, k+1, a, len(an)))
print("解析版题数", len(ans))
for i,(n,no,a,l) in enumerate(ans,1): print("%2d %-6s %-2d ans=%-32s anl=%d" % (i,n,no,a[:30],l))
json.dump(ans, open(r"E:\jin\netclass\data\export\_r737_ans.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

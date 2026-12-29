import pymupdf as fitz, re, json
P=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P)
def pn(a,b): return "".join(d[i].get_text("text", sort=True) for i in range(a,b))
def clean(t): return re.sub(r"[ \t\u3000]+","",t)
sol=pn(9,35)
MK=re.compile(r"基础过关练|拓展培优练|题型[一二三四五六七八九十]")
ms=list(MK.finditer(sol))
res=[]
for i,m in enumerate(ms):
    e=ms[i+1].start() if i+1<len(ms) else len(sol)
    bt=clean(sol[m.end():e])
    cur=[]; expect=1
    for mm in re.finditer(r"\n(\d{1,2})．", bt):
        if int(mm.group(1))==expect: cur.append((mm.start(),mm.end())); expect+=1
    for k in range(len(cur)):
        s=cur[k][1]; e2=cur[k+1][0] if k+1<len(cur) else len(bt)
        seg=bt[s:e2]
        mm=re.search(r"【答案】(.{1,120}?)(?=【分析】|【详解】|【点评】|$)", seg, re.S)
        a=mm.group(1).strip() if mm else ""
        i2=seg.find("【分析】")
        if i2<0: i2=seg.find("【详解】")
        an=seg[i2:].strip() if i2>=0 else ""
        res.append({"block":m.group(),"no":k+1,"answer":a,"analysis":an})
print("题数", len(res))
for i,x in enumerate(res,1): print("%2d %-5s %-2d %-40s anl=%d" % (i,x["block"],x["no"],x["answer"][:38],len(x["analysis"])))
json.dump(res, open(r"E:\jin\netclass\data\export\_r737_ans2.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

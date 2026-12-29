import pymupdf as fitz, re, json
P=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf"
d=fitz.open(P)
def norm(s):
    s=re.sub(r"\s+","",s or "")
    s=re.sub(r"第\d+页共\d+页","",s)
    s=re.sub(r"微信公众号[：:][^\n]{0,20}","",s)
    s=re.sub(r"5\.1认识方程分层练习（学生版）|5\.1认识方程分层练习（解析版）","",s)
    return s
def pages_norm(a,b):
    return norm("".join(d[i].get_text() for i in range(a,b)))
def split_sections(t):
    ms=list(re.finditer(r"题型[一二三四五六七八九十]", t))
    secs=[]
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else len(t)
        secs.append((i+1, t[m.start():end]))
    return secs
def split_qs(sec_text):
    out=[]; expect=1
    for m in re.finditer(r"\n\s*(\d{1,2})．", sec_text):
        n=int(m.group(1))
        if n==expect:
            out.append((n, m.end()))
            expect+=1
    return out
stu=pages_norm(0,6); sol=pages_norm(6,21)
print("学生版字数",len(stu),"解析版字数",len(sol))
ss=split_sections(stu); so=split_sections(sol)
print("学生版题型", [x[0] for x in ss], "解析版题型", [x[0] for x in so])
def build(t):
    qs=[]
    for si,st in split_sections(t):
        starts=split_qs(st)
        for k,(n,pos) in enumerate(starts):
            end=starts[k+1][1] if k+1<len(starts) else len(st)
            qs.append({"sec":si,"no":n,"text":st[pos-3:end].strip()})
    return qs
S=build(stu); O=build(sol)
print("学生版题数",len(S),"解析版题数",len(O))
for s in S[:6]: print("S",s["sec"],s["no"],repr(s["text"][:70]))
print("...")
for o in O[:6]: print("O",o["sec"],o["no"],repr(o["text"][:70]))
json.dump({"S":S,"O":O}, open(r"E:\jin\netclass\data\export\_r663_split.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("已存 _r663_split.json")

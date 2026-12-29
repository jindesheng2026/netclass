import pymupdf as fitz, re
P=r"E:\BaiduNetdiskDownload\初中整理266\七年级\七年级上册\新七上数学\浙教（数学）\新七上数学一课一练（浙教版）\5.1 认识方程（分层练习）.pdf".replace("七年级\\七年级上册\\新七上数学\\浙教（数学）\\新七上数学一课一练（浙教版）\\5.1 认识方程（分层练习）.pdf","")
P2=r"E:\BaiduNetdiskDownload\初中整理266\八年级\八年级上册\八上数学\人教版\【人教】八上数学一课一练-新版\17.2 用公式法分解因式（分层练习）.pdf"
d=fitz.open(P2)
sol="".join(d[i].get_text() for i in range(9,35))
for pos in (193,612,1052,17275):
    print("="*60, pos)
    print(sol[max(0,pos-60):pos+160].replace("\n"," | "))

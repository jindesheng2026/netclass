# -*- coding: utf-8 -*-
import fitz
pdf=r'D:\资料库\01 教学资源\初中\七年级\数学\专项训练\浙教版\第14讲 二元一次方程组90道计算题专项训练（9大题型）（解析版）.pdf'
doc=fitz.open(pdf)
pg=doc[0]
words=pg.get_text("words")
BRK=set('ìíîïï')
rows=[w for w in words if w[1]<240]
# y 聚类
rows.sort(key=lambda z:z[1])
lines=[]
for w in rows:
    placed=False
    for ln in lines:
        if abs(ln[0]-w[1])<4:
            ln[1].append(w); ln[0]=(ln[0]+w[1])/2; placed=True; break
    if not placed: lines.append([w[1],[w]])
lines.sort(key=lambda z:z[0])
for y,ws in lines:
    ws.sort(key=lambda z:z[0])
    toks=[w[4] for w in ws if w[4] not in BRK]
    print(f"y={y:6.1f}  " + " ".join(toks))
doc.close()

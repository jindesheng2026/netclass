import io,re
p=r"E:\jin\netclass\_r3_card.py"
s=io.open(p,encoding="utf-8").read()
lines=[]
for ln in s.split("\n"):
    if "四个点字符" in ln:
        ln='      ["左花括号被拆成 4 个孤立字符，等号前的表达式整体丢失",'
    lines.append(ln)
io.open(p,"w",encoding="utf-8").write("\n".join(lines))
print("ok")

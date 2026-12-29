import io
p=r"E:\jin\netclass\_r6_card.py"
s=io.open(p,encoding="utf-8").read()
s=s.replace("W, H = 1480, 1520","W, H = 1480, 1010")
s=s.replace("∗","*")
io.open(p,"w",encoding="utf-8").write(s); print("ok")

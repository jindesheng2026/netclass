# -*- coding: utf-8 -*-
import io
p=r"E:\jin\netclass\_r4_card.py"
s=io.open(p,encoding="utf-8").read()
rep={"a⁴·a³=a¹²":"a^4·a^3=a^12","a⁶÷a²=a³":"a^6÷a^2=a^3","(a³)²=a⁶":"(a^3)^2=a^6",
     "分析 C 项改 a⁶":"分析 C 项改 a^6","-₃ab²与4b²a":"-下标3ab²与4b²a"}
for k,v in rep.items(): s=s.replace(k,v)
s=s.replace('d.text((52, H - 40)','d.text((52, H - 68), "注：图内 ^n 即库中实际存入的 Unicode 上标（msyh 缺 4/6/12 字形，此处以 ^ 代替显示）", font=t17, fill=SUB)\nd.text((52, H - 40)')
io.open(p,"w",encoding="utf-8").write(s)
print("patched")

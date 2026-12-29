import re
src=open(r"E:\jin\netclass\mathfmt.py",encoding="utf-8").read()
print(len(src))
for m in re.finditer(r"def (\w+)\(|√|sqrt|RAD|根号", src):
    line=src[:m.start()].count("\n")+1
    print(line, src.split("\n")[line-1][:110])

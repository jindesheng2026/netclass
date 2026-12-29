import os
print(os.path.exists("qclean.py"))
if os.path.exists("qclean.py"):
    src=open("qclean.py",encoding="utf-8").read().split("\n")
    print("行数",len(src))
    for i,l in enumerate(src):
        s=l.strip()
        if "IMG" in s or "def " in s:
            print(i+1,s[:120])

src=open("parser.py",encoding="utf-8").read().split("\n")
for i,l in enumerate(src):
    s=l.strip()
    if "IMG" in s and ("stem" in s or "chunk" in s or "text" in s):
        print(i+1,s[:135])

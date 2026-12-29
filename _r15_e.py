src=open("parser.py",encoding="utf-8").read().split("\n")
for i,l in enumerate(src):
    s=l.strip()
    if s.startswith("def ") or s.startswith("class "):
        print(i+1,s[:100])

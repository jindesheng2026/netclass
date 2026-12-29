src=open("parser.py",encoding="utf-8").read().split("\n")
for i,l in enumerate(src):
    if "TABLE_LINE" in l:
        for j in range(max(0,i-6),min(len(src),i+4)):
            print(j+1,src[j][:130])
        print("-"*60)

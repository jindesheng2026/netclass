src=open("parser.py",encoding="utf-8").read().split("\n")
for i,l in enumerate(src[:60]):
    print(i+1,l[:150])

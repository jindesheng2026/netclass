for fn in ("parser.py","textkit.py"):
    src=open(fn,encoding="utf-8").read().split("\n")
    print("="*20,fn)
    for i,l in enumerate(src):
        s=l.strip()
        if ("IMG" in s) and any(k in s for k in ("count","ratio","len(","sub(","re.")):
            print(i+1,s[:120])

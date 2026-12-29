import re
for fn in ("parser.py","qa.py","ingest.py"):
    src=open(fn,encoding="utf-8").read().split("\n")
    hits=[(i+1,l) for i,l in enumerate(src) if "|" in l and ("'|'" in l or '"|"' in l or "| " in l or "' | '" in l)]
    print("="*20,fn,len(hits))
    for n,l in hits[:40]: print(n,l.strip()[:110])

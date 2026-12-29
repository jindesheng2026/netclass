# -*- coding: utf-8 -*-
import os, sys, re, sqlite3
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
MED=os.path.join(ROOT,"data","media")
for rid,tok in [(59351,"p59351t_295"),(59351,"p59351t_401"),(56912,"p56912t_200"),(59519,"p59519t_523"),(18267,"p18267t_121"),(18303,"p18303t_343"),(742862,"p742862t_096")]:
    d=os.path.join(MED,str(rid))
    fs=sorted(x for x in os.listdir(d) if tok[:9] in x) if os.path.isdir(d) else []
    print(rid, tok, "->", fs[:6])

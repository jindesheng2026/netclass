# -*- coding: utf-8 -*-
import sqlite3, json, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
clean = json.load(open(r"E:\jin\netclass\data\_p11_clean.json", encoding="utf-8"))
# 残文起点符号：联立/分段函数括号簇
SEG = ["ì", "í", "î", "ï", "{", "｛", "\uf0ec", "\uf0ef"]
def tail_cut(d):
    idx = [d.find(k) for k in SEG if k in d]
    if not idx: return d, None
    i = min(idx)
    return d[:i].rstrip(" ，,、−-"), d[i:]
ok = []; keep_broken = []
for x in clean:
    qid, rid, ans, lens, arr, stem = x
    d_new, tail = tail_cut(arr[3])
    if tail and len(d_new) >= 3:
        # 截断后 D 无汉字残文、不像孤立数字堆
        han = len(re.findall(r"[\u4e00-\u9fff]", d_new))
        if han <= 1:
            ok.append((qid, rid, ans, arr[3], d_new, tail))
        else:
            keep_broken.append((x, "han_tail"))
    else:
        keep_broken.append((x, "no_cut"))
print("可截尾:", len(ok), " 不可截:", len(keep_broken))
for x in ok:
    print("-"*22)
    print(x[0], "rid", x[1], "ans", repr(x[2]))
    print("  OLD:", repr(x[3]))
    print("  NEW:", repr(x[4]), " | 残尾:", repr(x[5][:40]))
json.dump([[a,b,c,d,e,f] for a,b,c,d,e,f in ok],
          open(r"E:\jin\netclass\data\_p17_trim.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

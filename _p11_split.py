# -*- coding: utf-8 -*-
import json, re
data = json.load(open(r"E:\jin\netclass\data\_p10_buckets.json", encoding="utf-8"))
fm = data["formula_merge"]
print("formula_merge:", len(fm))
# 残符号选项：单字符/等号尾巴/íìî
def broken(x):
    if len(x) <= 2: return True
    if x.strip().endswith(("=", "＝", "-", "−", "÷", "×")): return True
    if re.fullmatch(r"[íìî\s]+", x): return True
    return False
clean_head = []; broken_head = []
for qid, rid, ans, lens, arr, stem in fm:
    if all(not broken(x) for x in arr[:3]):
        clean_head.append((qid, rid, ans, lens, arr, stem))
    else:
        broken_head.append((qid, rid, ans, lens, arr, stem))
print("前三项完整:", len(clean_head), " 前三项残缺:", len(broken_head))
# answer 覆盖率
ans_ok = [x for x in clean_head if x[2] and x[2].strip()]
print("前三项完整且有答案:", len(ans_ok))
for x in clean_head[:30]:
    print("-"*22)
    print(x[0], "rid", x[1], "ans", repr(x[2]), "len", x[3])
    for y in x[4]:
        print("   ", repr(y[:68]))
json.dump([[x[0],x[1],x[2],x[3],x[4],x[5]] for x in clean_head],
          open(r"E:\jin\netclass\data\_p11_clean.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([[x[0],x[1],x[2],x[3],x[4],x[5]] for x in broken_head],
          open(r"E:\jin\netclass\data\_p11_broken.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)

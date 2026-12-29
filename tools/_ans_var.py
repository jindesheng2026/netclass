import os, re, json, collections
os.chdir(r"E:\jin\netclass")
rows = json.load(open(r"data\_ans_cmp_scan.json", encoding="utf-8"))
NORM = lambda s: re.sub(r'[\s．。，,；;:：]', '', s or '')
VAR = re.compile(r'^[A-Za-zα-ωΑ-Ω]{1,3}$')
cand = [r for r in rows if VAR.match(NORM(r["ans"])) and r["type"] in ("fill", "choice", "judge")]
print("库答案是纯变量且与解析不符:", len(cand))
print("按答案值:", collections.Counter(r["ans"] for r in cand).most_common(12))
print("\n样本 20:")
for r in cand[:20]:
    print("  q%d %s %s | 库:%-6s 解析:%s" % (r["qid"], r["subj"], r["type"][:4], r["ans"], r["ana"][:26]))
json.dump(cand, open(r"data\_ans_var.json","w",encoding="utf-8"), ensure_ascii=False)

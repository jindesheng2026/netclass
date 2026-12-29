import json
d=json.load(open(r"E:\jin\netclass\data\export\qc_scan_full.json",encoding="utf-8"))
for code in ("S06","M02","S05"):
    print("="*72, code, d["stat"].get(code))
    for s in d["samples"].get(code,[]):
        print(" %-8s rid%-6s seq%-4s %-58s %s" % (s["id"], s["rid"], s["seq"], s["stem"][:56], json.dumps(s["det"],ensure_ascii=False)[:70]))

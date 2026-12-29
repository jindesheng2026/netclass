import json
d=json.load(open(r"E:\jin\netclass\data\export\qc_scan_pilot.json",encoding="utf-8"))
for code in ("S05","S06","M02","M03"):
    print("="*70, code, d["stat"].get(code))
    for s in d["samples"].get(code,[]):
        print(" ", s["id"], s["rid"], s["seq"], "|", s["stem"][:70], "|", json.dumps(s["det"],ensure_ascii=False)[:80])

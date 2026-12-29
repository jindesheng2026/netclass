# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import app
rules = sorted(app.app.url_map.iter_rules(), key=lambda r: str(r))
print(len(rules), "routes")
for r in rules:
    print("%-52s %-22s %s" % (str(r), ",".join(sorted(r.methods - {"HEAD", "OPTIONS"})), r.endpoint))

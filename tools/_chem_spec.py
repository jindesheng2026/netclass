# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
import paper_specs
sp = paper_specs.for_paper("初中", "化学")
print("spec name:", sp["name"], "total:", sp["total"], "quota:", sp["quota"])
for s in sp["sections"]:
    print("  ", s["kind"], s["sub"], s["scores"], "sum", s["sum"])

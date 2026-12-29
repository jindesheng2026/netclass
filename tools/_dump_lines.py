import os, sys
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import textkit
p = sys.argv[1]
kw = sys.argv[2] if len(sys.argv) > 2 else ""
subsup = "--no" not in sys.argv
lines, _ = textkit.extract_text_lines(p, None, "dump", subsup=subsup)
out = os.path.join("data", "_dump.txt")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("行数", len(lines), "->", out)
if kw:
    for i, l in enumerate(lines):
        if kw in l:
            print("%4d | %s" % (i, l[:160]))

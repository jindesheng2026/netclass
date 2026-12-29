import os, re, sys, zipfile, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit
pdf = r"E:\jin\netclass\data\_doc2pdf\d348007d1a71.docx"
lines, imgs = textkit.extract_text_lines(pdf)
# 找题号行
nums = []
for l in lines:
    m = re.match(r"^\s*(\d{1,2})[．.、]", l)
    if m and len(l) < 200:
        nums.append((int(m.group(1)), l[:60]))
print("抽取到的题号(前 40):")
for n in nums[:40]: print("   ", n)
print("共", len(nums))
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
qs = c.execute("SELECT id, seq, qtype, substr(stem,1,40) s FROM questions WHERE resource_id=47649 ORDER BY seq").fetchall()
print("库里", len(qs), "题，seq:", [q["seq"] for q in qs])

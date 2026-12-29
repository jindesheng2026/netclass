# -*- coding: utf-8 -*-
"""识别 failed 里的「非试卷」：答题卡 / 答题纸 / 答案卡 / 答案卷。
判据（内容）：出现 ≥2 个考生信息词（姓名/班级/考号/准考证/条形码/座位号/涂/2B），
            且几乎不出现题号行（^\d+[.、]）——就是一张只有答题区的卡。
名字/目录命中只是候选，最终以内容判定为准。"""
import sys, os, re, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import textkit

con = sqlite3.connect(r"data\app.db", timeout=120)
con.row_factory = sqlite3.Row

W_NAME = "(name LIKE '%答题卡%' OR name LIKE '%答题纸%' OR name LIKE '%答案卡%')"
W_PATH = "(path LIKE '%答题卡%' OR path LIKE '%答题纸%' OR path LIKE '%答案卷%')"
rows = con.execute("""SELECT id, name, path, ext FROM resources
                      WHERE parse_status='failed' AND (""" + W_NAME + " OR " + W_PATH + """)""").fetchall()
print("候选卷:", len(rows))

INFO = ('姓名', '班级', '考号', '准考证', '条形码', '座位号', '涂黑', '2B', '2 B', '填涂', '缺考')
NUM = re.compile(r'^\s*\(?\d{1,3}\s*[.、．]')
ok, bad = [], []
for r in rows:
    p = r['path'] if os.path.isabs(r['path']) else os.path.join(r'E:\jin\netclass', r['path'])
    try:
        lines = textkit.extract_text_lines(p)
        lines = [x if isinstance(x, str) else ''.join(map(str, x)) for x in lines]
        txt = '\n'.join(lines)
    except Exception as e:
        bad.append((r['id'], r['name'], 'ERR %s' % e))
        continue
    hits = sum(1 for k in INFO if k in txt)
    nums = sum(1 for ln in lines if NUM.match(ln))
    verdict = hits >= 2 and nums <= 2
    (ok if verdict else bad).append((r['id'], r['name'], '信息词%d 题号行%d 行数%d' % (hits, nums, len(lines))))
    if not verdict and hits >= 1:
        print("  ? %s | %s | %s | %s" % (r['id'], r['name'][:44], hits, nums))

print("\n判为答题卡（非试卷）:", len(ok))
print("不判（需人工看）:", len(bad))
for x in bad[:15]:
    print("  ", x[0], x[1][:50], "|", x[2])
with open(r'data\export\nonpaper_答题卡_名单.csv', 'w', newline='', encoding='utf-8-sig') as f:
    import csv
    w = csv.writer(f)
    w.writerow(['rid', 'name', 'verdict', 'detail'])
    for x in ok:
        w.writerow([x[0], x[1], '非试卷', x[2]])
    for x in bad:
        w.writerow([x[0], x[1], '待定', x[2]])
print("\n明细 -> data\\export\\nonpaper_答题卡_名单.csv")

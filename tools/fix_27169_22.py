# -*- coding: utf-8 -*-
r"""fix_27169_22.py —— 修 #1287626：题干尾部混入解析版页眉（广告 logo 图 + 卷名）"""
import re, json, sqlite3, datetime

DB = r'E:\jin\netclass\data\app.db'
QID = 1287626
c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
r = c.execute("select * from questions where id=?", (QID,)).fetchone()
old = r['stem']
imgs = json.loads(r['images'] or '[]')

# 删：页眉 logo 图 + 卷名（在第 7 页顶部，解析版首页）
new = re.sub(r'\s*【IMG:p27169_p7_4\.png】\s*广东省深圳外国语学校八年级（上）期末数学试卷\s*$', '', old)
new = new.strip()
# 题干原本以「）【IMG:p27169_p6_1.png】」收尾，删完页眉后补回正常收尾
print('原长 %d 新长 %d' % (len(old), len(new)))
print('删掉 %d 字' % (len(old) - len(new)))
print('--- 新尾 80 字 ---')
print(new[-80:])
assert '广东省深圳外国语学校' not in new and 'p27169_p7_4' not in new
assert 'p27169_p6_1.png' in new, '题目配图不能被删'

keep = [x for x in imgs if x != 'p27169_p7_4.png']
print('images: %s -> %s' % (imgs, keep))

c.execute("update questions set stem=?, images=? where id=?", (new, json.dumps(keep, ensure_ascii=False), QID))
c.commit()
print('\n已写库。核对：')
n = c.execute("select length(stem), images, pickable from questions where id=?", (QID,)).fetchone()
print('  新长 %s 题图 %s pickable %s' % (n[0], n[1], n[2]))
c.close()

# 留痕
import csv, os
p = r'E:\jin\netclass\data\export\手工修正_题目_20261205.csv'
hdr = not os.path.exists(p)
with open(p, 'a', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    if hdr:
        w.writerow(['日期', '题id', '卷id', '问题', '处理'])
    w.writerow([datetime.date.today().isoformat(), QID, 27169,
                '题干尾部混入解析版页眉：广告 logo 图 p27169_p7_4.png + 卷名', '删除页眉文字与广告图，保留题目配图 p27169_p6_1.png'])
print('已留痕:', p)

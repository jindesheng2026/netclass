# -*- coding: utf-8 -*-
import sys, re, json, sqlite3, os, random
sys.path.insert(0, r'E:\jin\netclass')
IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
def norm(x):
    b = os.path.basename(str(x).replace('\\','/').strip())
    return os.path.splitext(b)[0]

rows = conn.execute("select id,resource_id,seq,stem,options,answer,analysis,images from questions "
                    "where images not in ('[]','','null')").fetchall()
random.seed(7)
samp = random.sample(rows, 400)
shown = 0
for qid, rid, seq, stem, opts, ans, ana, imgs in samp:
    try: arr = json.loads(imgs)
    except Exception: continue
    if not isinstance(arr, list) or not arr: continue
    refn = set(norm(x) for x in IMG.findall((stem or '')+'\n'+(opts or '')+'\n'+(ans or '')+'\n'+(ana or '')))
    junk = [x for x in arr if norm(x) not in refn]
    if not junk: continue
    shown += 1
    print('--- #%d 卷%d seq%s  数组%d 引用%d 删%d' % (qid, rid, seq, len(arr), len(refn), len(junk)))
    print('  stem:', re.sub(r'\s+', ' ', (stem or '')[:130]))
    print('  删:', ' | '.join(norm(j) for j in junk[:8]))
    if shown >= 12: break

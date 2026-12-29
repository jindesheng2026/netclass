# -*- coding: utf-8 -*-
import sys, re, json, sqlite3, os, random
sys.path.insert(0, r'E:\jin\netclass')
IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')
def key(x):
    b = os.path.basename(str(x).replace('\\','/').strip())
    return os.path.splitext(b)[0]

# A. 「说如图却无图」且清后数组会变空
rows = conn.execute("select id,resource_id,seq,stem,options,answer,analysis,images,pickable from questions "
                    "where stem like '%如图%' and images not in ('[]','','null')").fetchall()
hits = []
for qid, rid, seq, stem, opts, ans, ana, imgs, pk in rows:
    try: arr = json.loads(imgs)
    except Exception: continue
    if not isinstance(arr, list) or not arr: continue
    refk = set(key(x) for x in IMG.findall((stem or '')+'\n'+(opts or '')+'\n'+(ans or '')+'\n'+(ana or '')))
    keep = [x for x in arr if key(x) in refk]
    if not keep and '【IMG' not in (stem or '') and '【FIG' not in (stem or ''):
        hits.append((qid, rid, seq, stem, arr, pk))
print('A 说如图且无图 候选', len(hits))
random.seed(3)
for qid, rid, seq, stem, arr, pk in random.sample(hits, min(8, len(hits))):
    print('  #%d 卷%d seq%s 在池%d 数组%d' % (qid, rid, seq, pk, len(arr)))
    print('    ', re.sub(r'\s+',' ', (stem or '')[:110]))
    print('     数组:', ' | '.join(str(x) for x in arr[:4]))


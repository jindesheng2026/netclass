# -*- coding: utf-8 -*-
"""fig_orphan fix10 的补丁：修 31 条「补出的引用文件名不存在」

fix10 里未闭合标记的名字常是原名（p732106_p20_2.png），而 images 存的是瘦身副本
（p732106_x20_2_42.png）。本脚本按「p→x + 页_序」映射补全；映射不出来就把坏 tag 删掉、
改标 img_missing 待人工补图，不留下错引用。
"""
import sqlite3, json, os, re, datetime

DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
APPLY = '--apply' in __import__('sys').argv
REF = re.compile(r'【(?:IMG|FIG)[:：]\s*([^】\n【]{1,150})】')
P2X = re.compile(r'^(p\d+)_[pt](\d+)_(\d+)$')

con = sqlite3.connect(DB, timeout=300)
con.execute('PRAGMA busy_timeout=300000')
con.row_factory = sqlite3.Row
rows = con.execute("""SELECT b.qid,b.rid,b.act,q.stem,q.options,q.answer,q.analysis,q.images
                      FROM _figmark_bak b JOIN questions q ON q.id=b.qid
                      WHERE b.at>=? AND b.act IN ('mark','close_tag')""",
                   (datetime.date.today().isoformat(),)).fetchall()

plan = []
for qid, rid, act, stem, opt, ans, ana, imgs in rows:
    arr = json.loads(imgs or '[]')
    files = [os.path.basename(x) for x in arr]
    fields = [stem, opt, ans, ana]
    need = False
    new = []
    for f in fields:
        def sub(m):
            global need
            name = m.group(1).strip()
            if name in files or os.path.exists(os.path.join(MEDIA, str(rid), name)):
                return m.group(0)
            need = True
            base = re.sub(r'\.\w{2,5}$', '', name)
            mm = P2X.match(base)
            cand = []
            if mm:
                pat = '%s_x%s_%s_' % (mm.group(1), mm.group(2), mm.group(3))
                cand = [x for x in files if x.startswith(pat)]
            if not cand:
                cand = [x for x in files if x.startswith(base) and x != base]
            if cand:
                return ''.join('【IMG:%s】' % c for c in cand)
            return '___IMG_MISSING___'
        new.append(REF.sub(sub, f or '') if f else f)
    if need:
        plan.append((qid, rid, act, fields, new, files))

print('需修:', len(plan))
mapped = sum(1 for p in plan if not any('___IMG_MISSING___' in (x or '') for x in p[4]))
print('  能映射补全:', mapped, ' 需标缺图:', len(plan) - mapped)
for p in plan[:3]:
    print('  #%s %s' % (p[0], (p[4][0] or '')[-80:].replace('\n', ' ')))

if not APPLY:
    print('（dry run）')
    raise SystemExit

now = datetime.datetime.now().isoformat(timespec='seconds')
n_map = n_miss = 0
for qid, rid, act, old, new, files in plan:
    miss = any('___IMG_MISSING___' in (x or '') for x in new)
    new = [(x or '').replace('___IMG_MISSING___', '') for x in new]
    con.execute("UPDATE questions SET stem=?,options=?,answer=?,analysis=? WHERE id=?",
                (new[0], new[1], new[2], new[3], qid))
    con.execute("INSERT INTO q_review_log (qid,code,action,detail,at) VALUES (?,?,?,?,?)",
                (qid, 'FIGFIX', 'fig_fix_ref_name', 'miss' if miss else 'mapped', now))
    if miss:
        ex = con.execute("SELECT 1 FROM quality_flags WHERE qid=? AND flag='img_missing' AND active=1",
                         (qid,)).fetchone()
        if not ex:
            con.execute("""INSERT INTO quality_flags (qid,rid,flag,sev,detail,detected_at,source,active)
                           VALUES (?,?,?,?,?,?,?,1)""",
                        (qid, rid, 'img_missing', 1, '原卷有图但库内文件名对不上（figfix11）', now, 'figfix11'))
        n_miss += 1
    else:
        n_map += 1
con.commit()
print('已修：补全 %d，转缺图 %d' % (n_map, n_miss))
con.close()
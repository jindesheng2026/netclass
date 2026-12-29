# -*- coding: utf-8 -*-
"""apply：清掉 images 数组里任何字段都不引用的脏元素（不动文件、不动 pickable）。
--apply 才写库；默认 dry。"""
import sys, re, json, sqlite3, os, time
sys.path.insert(0, r'E:\jin\netclass')

APPLY = '--apply' in sys.argv
# 两套标记都要认：IMG（公式/行内图）与 FIG（明确插图）；兼容被上标脚本污染成下标的【IMG₁:…】和全角冒号
IMG = re.compile(u'【(?:IMG|FIG)[₀-₉]*[:：]([^】]+)】')
conn = sqlite3.connect(r'E:\jin\netclass\data\app.db')
conn.execute('PRAGMA busy_timeout=300000')

def norm(x):
    """比对键：去目录、去扩展名。同一张图的 wmf/emf/png/jpeg 是不同格式，必须视为同一引用。"""
    b = os.path.basename(str(x).replace('\\', '/').strip())
    return os.path.splitext(b)[0]

if APPLY:
    conn.execute("""CREATE TABLE IF NOT EXISTS _imgs_array_bak(
        qid INTEGER PRIMARY KEY, rid INTEGER, images TEXT, n_before INTEGER, n_after INTEGER, at TEXT)""")
    conn.commit()

cur = conn.execute("select id,resource_id,stem,options,answer,analysis,images,pickable from questions")
tot = done = elems = 0
emptyable = 0          # 整组无引用的题（不删，打 fig_orphan）
orphan_elems = 0
fig_noimg_drop = 0     # 其中「说如图却无图」的
t0 = time.time()
buf = []
orphan_buf = []
while True:
    rows = cur.fetchmany(20000)
    if not rows:
        break
    for qid, rid, stem, opts, ans, ana, imgs, pk in rows:
        tot += 1
        if not imgs or imgs in ('[]', 'null', 'None', '{}'):
            continue
        try:
            arr = json.loads(imgs)
            if not isinstance(arr, list):
                continue
        except Exception:
            continue
        txt = (stem or '') + '\n' + (opts or '') + '\n' + (ans or '') + '\n' + (ana or '')
        refn = set(norm(x) for x in IMG.findall(txt))
        keep, seen = [], set()
        junk = 0
        for x in arr:
            nx = norm(x)
            if nx in refn and nx not in seen:
                keep.append(x); seen.add(nx)
            elif nx in seen:
                junk += 1
            else:
                junk += 1
        if not junk:
            continue
        if not keep:
            # 整组都不被引用：不删。这类是「图在数组里但题干没图标记」的真问题（网页上本来就不显示），
            # 数组是唯一线索，删了就没法再补标记；改为打 flag 留待补标记。
            emptyable += 1
            orphan_elems += junk
            s = (stem or '')
            if '如图' in s and '【IMG' not in s and '【FIG' not in s:
                fig_noimg_drop += 1
            if IMG.search(txt) or '【IMG' in txt or '【FIG' in txt:
                # 已有【IMG:/【FIG:】引用（名字可能被瘦身/合成脚本重写，或右括号缺失），图可正常渲染 → 非孤儿
                continue
            if APPLY:
                orphan_buf.append((qid, rid, len(arr), junk))
                if len(orphan_buf) >= 20000:
                    conn.executemany("INSERT OR IGNORE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                                     "VALUES(?,?,?,?,?,?,?,1)",
                                     [(o[0], o[1], 'fig_orphan', 2, '数组%d张全未被引用，待补标记' % o[2],
                                       time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()), 'imgsdirty') for o in orphan_buf])
                    conn.commit(); orphan_buf.clear()
            continue
        done += 1
        elems += junk
        ni = json.dumps(keep, ensure_ascii=False)
        if APPLY:
            buf.append((qid, rid, imgs, len(arr), len(keep), ni))
            if len(buf) >= 5000:
                conn.executemany("INSERT OR REPLACE INTO _imgs_array_bak VALUES(?,?,?,?,?,?)",
                                 [(b[0], b[1], b[2], b[3], b[4], time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())) for b in buf])
                conn.executemany("UPDATE questions SET images=? WHERE id=?", [(b[5], b[0]) for b in buf])
                conn.commit()
                buf.clear()
                print('  ...已写', done, '题', int(time.time() - t0), 's', flush=True)

if APPLY and buf:
    conn.executemany("INSERT OR REPLACE INTO _imgs_array_bak VALUES(?,?,?,?,?,?)",
                     [(b[0], b[1], b[2], b[3], b[4], time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())) for b in buf])
    conn.executemany("UPDATE questions SET images=? WHERE id=?", [(b[5], b[0]) for b in buf])
    conn.commit()

if APPLY and orphan_buf:
    conn.executemany("INSERT OR IGNORE INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active) "
                     "VALUES(?,?,?,?,?,?,?,1)",
                     [(o[0], o[1], 'fig_orphan', 2, '数组%d张全未被引用，待补标记' % o[2],
                       time.strftime('%Y-%m-%d %H:%M:%S', time.localtime()), 'imgsdirty') for o in orphan_buf])
    conn.commit()

print(('APPLY' if APPLY else 'DRY '), '总行', tot, '可清脏题', done, '清掉元素', elems)
print('整组无引用不删', emptyable, '（元素 %d）其中说如图却无图 %d' % (orphan_elems, fig_noimg_drop))
if APPLY:
    print('备份行数', conn.execute('select count(*) from _imgs_array_bak').fetchone()[0])
    print('fig_orphan 标记', conn.execute("select count(*) from quality_flags where flag='fig_orphan'").fetchone()[0])
    print('池量', conn.execute('select count(*) from questions where pickable=1').fetchone()[0])

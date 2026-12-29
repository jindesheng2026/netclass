# -*- coding: utf-8 -*-
"""fig_orphan 第五轮：为“题干提到图但无标记”的 850 题补图标记
规则：定位题干中第一个“图”字所在句的句末标点（。？．!），在其后插入该题全部图片标记（按数组顺序）；
      若找不到标点则追加到题干末尾。疑似广告图（彩色竖版）直接丢弃；全部丢弃则清空数组。
"""
import sys, json, os, re, sqlite3, datetime
from PIL import Image

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
MARK = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]')
GUIDE = re.compile(r'(如\s*图|下\s*图|上\s*图|见\s*图|图\s*中|图\s*形|示意图|统计图|坐标图|折线图|条形图|扇形图|图象|图案)')
TODAY = datetime.date.today().strftime('%Y%m%d')


def is_ad(p):
    try:
        im = Image.open(p).convert('RGB')
    except Exception:
        return False
    w, h = im.size
    if not w or not h:
        return False
    sm = im.resize((60, 60))
    px = list(sm.getdata())
    colored = sum(1 for r, g, b in px if max(r, g, b) - min(r, g, b) > 40) / len(px)
    return colored > 0.15 and h > w * 1.2


conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.images
                       FROM quality_flags f JOIN questions q ON q.id = f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchall()

plan = []
for r in rows:
    arr = json.loads(r['images'] or '[]')
    if not arr:
        continue
    stem = r['stem'] or ''
    if MARK.search(stem):
        continue                     # 已有标记，交给下一轮
    keep, dropped = [], []
    for a in arr:
        p = os.path.join(MEDIA, str(r['resource_id']), os.path.basename(a))
        (dropped if is_ad(p) else keep).append(a)
    if not keep:
        plan.append((r, 'clear', '', dropped))
        continue
    g = GUIDE.search(stem)
    if g and re.search(r'(画出|绘制|作出|补全|画一画)', stem) and not re.search(r'(如\s*图|下\s*图|上\s*图|见\s*图|图\s*所示)', stem):
        g = None    # 作图指令题由学生自画；但像「绘制如图所示的条形图」是指描摹现成图，保留
    if not g:
        plan.append((r, 'clear', '', arr))    # “图”字非图引用（地图/图书等）→ 图与本題无关，清数组
        continue
    idx = g.start()
    m = re.search(r'[。？?！!．.]', stem[idx:])
    pos = idx + m.end() if m else len(stem)
    marks = ''.join('【IMG:%s】' % os.path.basename(a) for a in keep)
    new = stem[:pos] + marks + stem[pos:]
    plan.append((r, 'mark', new, dropped))

print('待处理 %d 题（补标记 %d / 清数组 %d）' % (
    len(plan), sum(1 for p in plan if p[1] == 'mark'), sum(1 for p in plan if p[1] == 'clear')))
for r, act, new, dropped in plan[:5]:
    print('  #%s %s' % (r['id'], act))
    print('     ', (new or r['stem'] or '')[:90].replace('\n', ' '))

if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak (
  qid INTEGER, act TEXT, old_images TEXT, new_images TEXT, note TEXT, ts TEXT)""")
now = datetime.datetime.now().isoformat(timespec='seconds')
nm = nc = 0
for r, act, new, dropped in plan:
    if act == 'mark':
        conn.execute("INSERT INTO _figmark_bak (qid,rid,act,old_stem,old_images,at) VALUES (?,?,?,?,?,?)",
                     (r['id'], 'mark2', r['images'], new, 'drop_ad=%d' % len(dropped), now))
        conn.execute("UPDATE questions SET stem=? WHERE id=?", (new, r['id']))
        nm += 1
    else:
        conn.execute("INSERT INTO _figmark_bak (qid,rid,act,old_stem,old_images,at) VALUES (?,?,?,?,?,?)",
                     (r['id'], 'clear_ad', r['images'], '[]', 'all_ad', now))
        conn.execute("UPDATE questions SET images='[]' WHERE id=?", (r['id'],))
        nc += 1
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | marked_fig' "
                 "WHERE qid=? AND flag='fig_orphan'", (r['id'],))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (r['id'], 'FIGFIX', 'fig_mark2', act, now))
conn.commit()
left = conn.execute("SELECT COUNT(*) FROM quality_flags f JOIN questions q ON q.id=f.qid "
                    "WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1").fetchone()[0]
print('已处理 %d 题（补标记 %d / 清数组 %d）；剩余 fig_orphan 在池 %d' % (len(plan), nm, nc, left))
conn.close()



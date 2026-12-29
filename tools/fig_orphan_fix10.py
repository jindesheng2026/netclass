# -*- coding: utf-8 -*-
"""fig_orphan 收口（第十轮）：把剩余台账（全部落在已出池题上）一次修完并归档

前几轮只处理 pickable=1 的题，剩下 9,087 条都在已出池题上，页面台账一直挂着。
本脚本对「所有 active 的 fig_orphan」按同一套判据分级处理（不改 pickable，只清数据与标记）：

  A. 文本已有【IMG/【FIG（无论闭合）：把未闭合的补上 】，数组保留        → close_tag
  B. 零引用 + 题干无「图」字：清空 images                              → clear_img
  C. 零引用 + 强指引（如图/下图/图形/统计图/示意图…）且不是作图指令题：句末补标记 → mark
  D. 零引用 + 只有弱「图」字（地图/图书等）或作图指令题：清空 images     → clear_img
  E. 数组里的图全是空白图/彩色竖版广告图：剔除，全剔则清空             → clear_ad

用法：python tools/fig_orphan_fix10.py [--apply]
"""
import sys, json, os, re, sqlite3, datetime
from PIL import Image

APPLY = '--apply' in sys.argv
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
REF_OPEN = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})')
REF_CLOSED = re.compile(r'【\s*(?:IMG|FIG)\s*[:：]\s*([^】\n【]{1,150})】')
STRONG = re.compile(r'(如\s*图|按\s*图|依\s*图|用\s*图|下\s*图|上\s*图|见\s*图|图\s*中|图\s*形'
                    r'|图\s*[0-9甲乙丙丁①②③④⑤⑥]|图\s*所示|示意图|统计图|坐标图|折线图|条形图|扇形图|图案|实物图)')
DRAW = re.compile(r'(画出|绘制|作出|补全|画一画|作图)')
GUIDED = re.compile(r'(如\s*图|下\s*图|上\s*图|见\s*图|图\s*所示)')


def fix_unclosed(t, arr=()):
    if not t:
        return t, 0
    names = [os.path.basename(a) for a in arr]
    out, pos, n = [], 0, 0
    for m in REF_OPEN.finditer(t):
        end = m.end()
        name = m.group(1).strip()
        if end < len(t) and t[end] == '】':
            continue
        # 名字被截断：恰好是数组中某个文件名的前缀时补全为完整文件名
        if name and not name.endswith(('】',)):
            cand = [x for x in names if x.startswith(name) and x != name]
            if len(cand) == 1:
                name = cand[0]
        if ('【IMG:%s】' % name) in t or ('【FIG:%s】' % name) in t:
            out.append(t[pos:m.start()]); pos = end; n += 1
        else:
            out.append(t[pos:m.start()]); out.append('【IMG:%s】' % name); pos = end; n += 1
    if not n:
        return t, 0
    out.append(t[pos:])
    return ''.join(out), n


def is_junk(p):
    """只判「空白图」和「超小碎片」；彩色竖版不判垃圾（照片、电路图、几何图都是彩色竖版，判了会误删）"""
    try:
        im = Image.open(p).convert('RGB')
    except Exception:
        return False
    w, h = im.size
    if not w or not h:
        return False
    if w < 40 or h < 40:
        return True                     # 碎片
    sm = im.resize((80, 80))
    px = list(sm.getdata())
    dark = sum(1 for r, g, b in px if (r + g + b) / 3 < 235) / len(px)
    return dark < 0.006                 # 空白


conn = sqlite3.connect(DB, timeout=300)
conn.execute('PRAGMA busy_timeout=300000')
conn.row_factory = sqlite3.Row
rows = conn.execute("""SELECT q.id, q.resource_id, q.stem, q.options, q.answer, q.analysis, q.images
                       FROM quality_flags f JOIN questions q ON q.id=f.qid
                       WHERE f.flag='fig_orphan' AND f.active=1""").fetchall()

plan = []
for r in rows:
    try:
        arr = json.loads(r['images'] or '[]')
    except Exception:
        arr = []
    text = '\n'.join([r['stem'] or '', r['options'] or '', r['answer'] or '', r['analysis'] or ''])
    ns, no, na, nx = r['stem'], r['options'], r['answer'], r['analysis']
    if '【IMG' in text or '【FIG' in text:
        ns, n1 = fix_unclosed(r['stem'], arr)
        no, n2 = fix_unclosed(r['options'], arr)
        na, n3 = fix_unclosed(r['answer'], arr)
        nx, n4 = fix_unclosed(r['analysis'], arr)
        plan.append(('close_tag' if (n1 + n2 + n3 + n4) else 'keep_ref', r, arr, (ns, no, na, nx), n1 + n2 + n3 + n4))
        continue
    if not arr:
        plan.append(('flag_only', r, arr, (ns, no, na, nx), 0))
        continue
    # 剔除垃圾图
    keep = []
    for a in arr:
        p = os.path.join(MEDIA, str(r['resource_id']), os.path.basename(a))
        if not is_junk(p):
            keep.append(a)
    junk = len(arr) - len(keep)
    stem = ns or ''
    g = STRONG.search(stem)
    # 有强图指引且还有可用图 → 补标记（不删）；只有全空白/全碎片或弱图字才清空
    if keep and g and not (DRAW.search(stem) and not GUIDED.search(stem)):
        m = re.search(r'[。？?！!．.]', stem[g.start():])
        pos = g.start() + m.end() if m else len(stem)
        marks = ''.join('【IMG:%s】' % os.path.basename(a) for a in keep)
        plan.append(('mark', r, keep, (stem[:pos] + marks + stem[pos:], no, na, nx), junk))
    elif g and not keep:
        # 题干要图，但库里只剩空白/碎片 → 真缺图，转 img_missing 而不是静默清掉
        plan.append(('img_missing', r, [], (ns, no, na, nx), junk + len(keep)))
    else:
        plan.append(('clear_img', r, [], (ns, no, na, nx), junk + len(keep)))

from collections import Counter
print('待处理 %d 条:' % len(plan), dict(Counter(p[0] for p in plan)))
for p in plan[:5]:
    print('  %-9s #%s %s' % (p[0], p[1]['id'], (p[3][0] or '')[:70].replace('\n', ' ')))

if '--show' in sys.argv:
    for kind in ('mark', 'close_tag'):
        print('=== %s ===' % kind)
        for p in [x for x in plan if x[0] == kind][:4]:
            print('#%s before: %s' % (p[1]['id'], (p[1]['stem'] or '')[:100].replace('\n', ' ')))
            print('#%s after : %s' % (p[1]['id'], (p[3][0] or '')[:130].replace('\n', ' ')))
    sys.exit(0)

if not APPLY:
    print('（dry run，加 --apply 执行）')
    sys.exit(0)

now = datetime.datetime.now().isoformat(timespec='seconds')
conn.execute("""CREATE TABLE IF NOT EXISTS _figmark_bak
                (qid INTEGER, rid INTEGER, act TEXT, old_stem TEXT, old_images TEXT, at TEXT)""")
done = 0
for act, r, keep, fields, note in plan:
    ns, no, na, nx = fields
    conn.execute("INSERT INTO _figmark_bak (qid,rid,act,old_stem,old_images,at) VALUES (?,?,?,?,?,?)",
                 (r['id'], r['resource_id'], act, r['stem'], r['images'], now))
    conn.execute("UPDATE questions SET stem=?, options=?, answer=?, analysis=?, images=? WHERE id=?",
                 (ns, no, na, nx, json.dumps(keep, ensure_ascii=False), r['id']))
    conn.execute("UPDATE quality_flags SET active=0, detail=COALESCE(detail,'')||' | archived:' || ? "
                 "WHERE qid=? AND flag='fig_orphan'", (act, r['id']))
    conn.execute("INSERT INTO q_review_log (qid, code, action, detail, at) VALUES (?,?,?,?,?)",
                 (r['id'], 'FIGFIX', 'fig_archive_' + act, 'n=%d' % note, now))
    if act == 'img_missing':
        ex = conn.execute("SELECT 1 FROM quality_flags WHERE qid=? AND flag='img_missing' AND active=1",
                          (r['id'],)).fetchone()
        if not ex:
            conn.execute("""INSERT INTO quality_flags (qid, rid, flag, sev, detail, detected_at, source, active)
                            VALUES (?,?,?,?,?,?,?,1)""",
                         (r['id'], r['resource_id'], 'img_missing', 1,
                          '题干引用图，但库内图全为空白/碎片（figfix10 转入）', now, 'figfix10'))
    done += 1
conn.commit()
left = conn.execute("SELECT COUNT(*) n FROM quality_flags WHERE flag='fig_orphan' AND active=1").fetchone()['n']
inpool = conn.execute("""SELECT COUNT(*) n FROM quality_flags f JOIN questions q ON q.id=f.qid
                         WHERE f.flag='fig_orphan' AND f.active=1 AND q.pickable=1""").fetchone()['n']
print('已处理 %d 条；剩 fig_orphan active %d（在池 %d）' % (done, left, inpool))
conn.close()
# -*- coding: utf-8 -*-
r"""stage4_ana.py —— 解析题号不符：看偏移模式"""
import sqlite3, re, collections

DB = r'E:\jin\netclass\data\app.db'
RE_HEAD = re.compile(r'^\s*(?:【[^】]{2,4}】)?\s*(\d{1,2})\s*[．.、]')
c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
res = {rid: (s or '', n or '') for rid, s, n in c.execute("select id, subject, name from resources")}

per = collections.defaultdict(list)   # rid -> [(seq, 解析号, qid)]
for qid, rid, seq, ana in c.execute(
        "select id, resource_id, seq, analysis from questions where pickable=1 "
        "and length(coalesce(analysis,''))>0"):
    if rid in BLOCKED:
        continue
    m = RE_HEAD.match(ana)
    if m and seq and int(m.group(1)) != int(seq):
        per[rid].append((seq, int(m.group(1)), qid))

print('涉及 %d 卷' % len(per))
# 每卷的偏移分布
uniform = []
other = []
for rid, lst in per.items():
    offs = set(a - b for b, a, _ in lst)
    if len(offs) == 1:
        uniform.append((rid, len(lst), offs.pop()))
    else:
        other.append((rid, len(lst), sorted(offs)))
print('整卷统一偏移: %d 卷（题数 %d）' % (len(uniform), sum(x[1] for x in uniform)))
print('混合偏移    : %d 卷（题数 %d）' % (len(other), sum(x[1] for x in other)))

print('\n=== 统一偏移 top 12 ===')
for rid, n, off in sorted(uniform, key=lambda x: -x[1])[:12]:
    print('  卷%-7d %2d 题  偏移 %+d  %s' % (rid, n, off, res.get(rid, ('', ''))[1][:40]))
print('\n=== 混合偏移 top 8 ===')
for rid, n, offs in sorted(other, key=lambda x: -x[1])[:8]:
    print('  卷%-7d %2d 题  偏移集 %s  %s' % (rid, n, offs[:6], res.get(rid, ('', ''))[1][:40]))

# 抽一卷统一偏移的看能否整体平移
if uniform:
    rid = sorted(uniform, key=lambda x: -x[1])[0][0]
    print('\n=== 卷 %d 的全部题号对照 ===' % rid)
    for seq, qid, ana in c.execute(
            "select seq, id, analysis from questions where resource_id=? and pickable=1 order by seq", (rid,)):
        m = RE_HEAD.match(ana or '')
        print('  seq%-3d 解析号=%-4s  #%-8d  %s' % (seq, m.group(1) if m else '-', qid,
                                                   (ana or '')[:60].replace('\n', ' ')))
c.close()

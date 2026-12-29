# -*- coding: utf-8 -*-
u"""页脚冒充题：扫描 + 抽样。判据（题干很短且形如页码/页脚）"""
import os, sys, sqlite3, re, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
c = sqlite3.connect(DB, timeout=120)
c.row_factory = sqlite3.Row

PAT = [
    (u'第页共页', re.compile(u'第\\s*页\\s*[，,]?\\s*共\\s*页')),
    (u'第N页共M页', re.compile(u'第\\s*[0-9一二三四五六七八九十]+\\s*页\\s*[，,（(]?\\s*共\\s*[0-9]+\\s*页')),
    (u'第N页', re.compile(u'^\\s*第\\s*[0-9]+\\s*页\\s*$')),
    (u'N/M页码', re.compile(u'^\\s*[0-9]{1,3}\\s*[/／]\\s*[0-9]{1,3}\\s*$')),
    (u'共M页', re.compile(u'^\\s*共\\s*[0-9]+\\s*页\\s*$')),
]

rows = c.execute("""SELECT id,resource_id,seq,stem,options,answer,analysis
                    FROM questions WHERE pickable=1 AND length(coalesce(stem,''))<=60""").fetchall()
print(u'短题干（<=60字）在池题 %d 条' % len(rows))
hit = []
for r in rows:
    s = (r['stem'] or '').replace('\n', ' ')
    ss = s.strip()
    for name, pat in PAT:
        if pat.search(s):
            # 只有「整题就是页脚」才算：题干去掉页脚/图标记后几乎不剩东西
            core = re.sub(u'【IMG:[^】]+】', '', ss)
            core = re.sub(u'第\\s*[0-9一二三四五六七八九十]*\\s*页\\s*[，,]?\\s*共\\s*[0-9]*\\s*页\\s*[0-9]*\\s*[0-9]*', '', core)
            core = re.sub(u'[\\s，,。、：:．.\\-—_/／（）()]+', '', core)
            if len(core) <= 8:
                hit.append((r['id'], r['resource_id'], r['seq'], name, s[:40], r['options']))
            break
print(u'命中页脚形态 %d 条' % len(hit))
for h in hit[:25]:
    print(u'  #%s 卷%s seq=%s [%s] | %s | opts=%s' % (h[0], h[1], h[2], h[3], h[4], (h[5] or '')[:30]))
tag = {}
for h in hit:
    tag[h[3]] = tag.get(h[3], 0) + 1
print(u'按判据分布：', tag)

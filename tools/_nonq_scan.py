# -*- coding: utf-8 -*-
u"""非题行普查：页脚、密封线、纯数字、残题（无选项无答案的短条）"""
import os, sys, sqlite3, re, json
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row

rows = c.execute("""SELECT id,resource_id,seq,stem,options,answer FROM questions
                    WHERE pickable=1 AND length(coalesce(stem,''))<=80""").fetchall()
print(u'候选池（题干<=80字）%d 条' % len(rows))

KINDS = {
    '页脚': re.compile(u'第\\s*[0-9一二三四五六七八九十]*\\s*页\\s*[，,]?\\s*共\\s*[0-9]*\\s*页'),
    '密封线': re.compile(u'密封线|准考证号|装订线'),
    '纯数字': re.compile(u'^\\s*[-—－]?\\s*[0-9]{1,4}\\s*[-—－]?\\s*$'),
    '校名抬头': re.compile(u'^(学校|班级|姓名|学号|考号)\\s*[:：]?\\s*$'),
}
cnt = {k: 0 for k in KINDS}
samples = {k: [] for k in KINDS}
for r in rows:
    ss = (r['stem'] or '').replace('\n', ' ').strip()
    for k, pat in KINDS.items():
        if pat.search(ss):
            core = re.sub(u'【IMG:[^】]+】', '', ss)
            core = re.sub(u'第\\s*[0-9一二三四五六七八九十]*\\s*页\\s*[，,]?\\s*共\\s*[0-9]*\\s*页[0-9 ]*', '', core)
            core = re.sub(u'[\\s，,。、：:．.\\-—_/／（）()]+', '', core)
            if len(core) <= 8:
                cnt[k] += 1
                if len(samples[k]) < 6:
                    samples[k].append((r['id'], r['resource_id'], ss[:40], (r['options'] or '')[:24], (r['answer'] or '')[:6]))
            break
for k in KINDS:
    print(u'%s：%d 条' % (k, cnt[k]))
    for s in samples[k]:
        print(u'   #%s 卷%s | %s | opts=%s ans=%s' % s)
print(u'合计 %d 条' % sum(cnt.values()))

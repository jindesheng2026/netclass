# -*- coding: utf-8 -*-
"""同题副本答案比对：同一道题在库里往往有多份，答案应当一致；
不一致说明至少一份串位/算错。只读，不写库。"""
import sys, os, re, json, csv, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); os.chdir(ROOT)
import db

def norm_stem(s):
    s = re.sub(r'【IMG:[^】]*】', '', s or '')
    s = re.sub(r'[\s（）()【】\[\]［］、，。；：？,.;:?!—\-－_·×÷=＝"“”\'’]+', '', s)
    return s
def norm_ans(a):
    a = re.sub(r'[\s（）()【】、，。；：,.;:?—\-－_]+', '', a or '')
    return a

rows = db.qall("SELECT id, resource_id, stem, answer, has_answer FROM questions")
print('总题', len(rows), flush=True)
groups = collections.defaultdict(list)
for r in rows:
    k = norm_stem(r['stem'])
    if len(k) < 8: continue
    groups[k[:26]].append(r)
print('指纹组', len(groups), flush=True)

conf, multi = [], 0
for k, g in groups.items():
    if len(g) < 2: continue
    multi += 1
    ans = collections.defaultdict(list)
    for r in g:
        a = norm_ans(r['answer'])
        if not a: continue
        ans[a].append(r)
    if len(ans) < 2: continue
    # 少数派标出
    counts = {a: len(v) for a, v in ans.items()}
    major = max(counts, key=counts.get)
    for a, lst in ans.items():
        if a == major: continue
        for r in lst:
            conf.append({'qid': r['id'], 'rid': r['resource_id'], 'ans': (r['answer'] or '').replace('\n',' ')[:40],
                         'major': (ans[major][0]['answer'] or '').replace('\n',' ')[:40],
                         'n': len(g), 'k': k[:30]})
print('重复组 %d，答案冲突题 %d' % (multi, len(conf)))
for c in conf[:12]:
    print('  #%d ans「%s」 vs 多数「%s」 (%d份) | %s' % (c['qid'], c['ans'], c['major'], c['n'], c['k'][:26]))
with open('data/同题答案冲突_清单.csv','w',encoding='utf-8-sig',newline='') as f:
    w = csv.DictWriter(f, fieldnames=['qid','rid','ans','major','n','k']); w.writeheader(); w.writerows(conf)
print('存 data/同题答案冲突_清单.csv')

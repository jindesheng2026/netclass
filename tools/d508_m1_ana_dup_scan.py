# -*- coding: utf-8 -*-
"""D508-M1 解析块批量错配全库只读扫描（§202）。
形态：同一 rid 内，≥3 道题干各异的题挂上逐字相同的解析块（整卷抽取时解析块错位重复挂载）。
判据：
  - 解析归一化长 >=40（去标记/空白/标点），排除纯套话点评；
  - 同 rid 内同解析哈希 >=3 题；
  - 组内题干归一化去重 >=3（排除同题副本）；
  - 置信档：高置信=答案众数占比>=0.8 或解析演算信号(多位数字/坐标/故选结论)>=2；其余中置信。
输出题级 + 组级台账到 data/export。只读，不写库、不接闸、不自动删。
"""
import sqlite3, re, hashlib, collections, csv, os, datetime
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
MARK = re.compile(r'【[^】]*】|【IMG:[^】]*】')
NUM = re.compile(r'\d{2,}|\d+\.\d+|[（(]-?\d+[，,]\s*-?\d+[)）]|故选\s*[ABCD]|答案为\s*[ABCD]')

def norm(t):
    if not t: return ''
    t = MARK.sub('', t); t = re.sub(r'\s+', '', t); t = re.sub(r'[，。、；：（）()．.,:;]', '', t)
    return t

def main():
    c = sqlite3.connect(r'file:%s?mode=ro' % DB, uri=True); c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id,resource_id,seq,qtype,pickable,has_answer,stem,answer,analysis
                         FROM questions WHERE analysis IS NOT NULL AND length(analysis)>=30""").fetchall()
    by = collections.defaultdict(list)
    for q in rows:
        n = norm(q['analysis'])
        if len(n) >= 40:
            by[hashlib.md5(n.encode()).hexdigest()].append(q)
    groups = []
    for h, v in by.items():
        if len({x['resource_id'] for x in v}) != 1 or len(v) < 3: continue
        if len({norm(x['stem']) for x in v}) < 3: continue
        ans = [(x['answer'] or '').strip().replace('\n', ' ')[:10] for x in v]
        cnt = collections.Counter(ans); top, topn = cnt.most_common(1)[0]; ratio = topn / len(v)
        nn = len(NUM.findall(v[0]['analysis'])); high = ratio >= 0.8 or nn >= 2
        groups.append(dict(rid=v[0]['resource_id'], v=v, ratio=ratio, top=top, nn=nn, high=high,
                           head=norm(v[0]['analysis'])[:40]))
    groups.sort(key=lambda g: (-len(g['v']), -sum(x['pickable'] for x in g['v'])))
    today = datetime.date.today().strftime('%Y%m%d')
    f1 = os.path.join(EXP, f'_m1_解析批量错配候选_{today}.csv')
    f2 = os.path.join(EXP, f'_m1_错配组级台账_{today}.csv')
    with open(f1, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp); w.writerow(['rid','gid','conf','qid','seq','qtype','pickable','has_answer',
                                        'answer','ans_mode','mode_ratio','ana_num','stem','analysis_head'])
        for gi, g in enumerate(groups, 1):
            tag = '高置信' if g['high'] else '中置信'
            for x in g['v']:
                w.writerow([g['rid'], gi, tag, x['id'], x['seq'], x['qtype'], x['pickable'], x['has_answer'],
                            (x['answer'] or '').replace('\n', ' '), g['top'], f"{g['ratio']:.2f}", g['nn'],
                            (x['stem'] or '').replace('\n', ' '), g['head']])
    with open(f2, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp); w.writerow(['rid','gid','conf','n题','在池','答案众数','众数占比','解析演算信号数','解析首句','qids'])
        for gi, g in enumerate(groups, 1):
            w.writerow([g['rid'], gi, '高置信' if g['high'] else '中置信', len(g['v']),
                        sum(x['pickable'] for x in g['v']), g['top'], f"{g['ratio']:.2f}", g['nn'],
                        g['head'], ';'.join(str(x['id']) for x in g['v'])])
    hi = [g for g in groups if g['high']]
    print('总组', len(groups), '题', sum(len(g['v']) for g in groups), '在池',
          sum(x['pickable'] for g in groups for x in g['v']))
    print('高置信组', len(hi), '题', sum(len(g['v']) for g in hi),
          '在池', sum(x['pickable'] for g in hi for x in g['v']))
    print('写出', f1, f2)

if __name__ == '__main__':
    main()

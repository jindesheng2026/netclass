# -*- coding: utf-8 -*-
"""M1 人工看图优先档：高置信 + 脱节题面数据 >=3（剔除角度常数/年份/题号）。
只读，出看图清单，不接闸不写库。清单供人工核对解析是否与题干同题。"""
import sqlite3, re, hashlib, collections, csv, os, datetime
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
MARK = re.compile(r'【[^】]*】|【IMG:[^】]*】')
NUM = re.compile(r'\d+\.\d+|\d{2,}|\d+%')
ANGLE = {'30','45','60','90','120','135','180','360','0'}
YEAR = {str(y) for y in range(2018, 2027)}
CONF = re.compile(r'\d{2,}|\d+\.\d+|故选\s*[ABCD]')

def norm(t):
    if not t: return ''
    t = MARK.sub('', t); t = re.sub(r'\s+', '', t); t = re.sub(r'[，。、；：（）()．.,:;]', '', t)
    return t
def nums(t): return {x for x in NUM.findall(t or '') if x not in ANGLE and x not in YEAR}

def main():
    c = sqlite3.connect(r'file:%s?mode=ro' % DB, uri=True); c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id,resource_id,seq,qtype,pickable,has_answer,stem,answer,analysis
                        FROM questions WHERE analysis IS NOT NULL AND length(analysis)>=30""").fetchall()
    by = collections.defaultdict(list)
    for q in rows:
        n = norm(q['analysis'])
        if len(n) >= 40: by[hashlib.md5(n.encode()).hexdigest()].append(q)
    groups = []
    for h, v in by.items():
        if len({x['resource_id'] for x in v}) != 1 or len(v) < 3: continue
        if len({norm(x['stem']) for x in v}) < 3: continue
        ans = [(x['answer'] or '').strip().replace('\n', ' ')[:10] for x in v]
        cnt = collections.Counter(ans); top, topn = cnt.most_common(1)[0]; ratio = topn/len(v)
        nn = len(CONF.findall(v[0]['analysis']))
        if not (ratio >= 0.8 or nn >= 2): continue
        su = set()
        for x in v: su |= nums(x['stem'])
        extra = nums(v[0]['analysis']) - su
        if len(extra) < 3: continue
        groups.append((v, sorted(extra), ratio, top))
    groups.sort(key=lambda g: (-sum(x['pickable'] for x in g[0]), -len(g[0])))
    today = datetime.date.today().strftime('%Y%m%d')
    out = os.path.join(EXP, f'_m1_人工看图优先档_{today}.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp); w.writerow(['rid','gid','qid','seq','qtype','pickable','has_answer',
                                        'answer','ans_mode','脱节数据','stem','analysis_head'])
        for gi, (v, extra, ratio, top) in enumerate(groups, 1):
            for x in v:
                w.writerow([v[0]['resource_id'], gi, x['id'], x['seq'], x['qtype'], x['pickable'],
                            x['has_answer'], (x['answer'] or '').replace('\n', ' '), top,
                            ';'.join(extra), (x['stem'] or '').replace('\n', ' '), norm(x['analysis'])[:60]])
    tp = sum(len(g[0]) for g in groups); pp = sum(x['pickable'] for g in groups for x in g[0])
    print('看图优先档', len(groups), '组 题', tp, '在池', pp)
    print('写出', out)

if __name__ == '__main__':
    main()

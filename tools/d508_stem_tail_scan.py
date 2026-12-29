# -*- coding: utf-8 -*-
"""D508 新族：题干后部混入其他 全库只读扫描。
分档：
 C   典例/变式/题号引导词 + 双卷标（讲义例题/下题粘连尾部），高优先人工看图
 C'  双卷标但无引导词，留档观察
 D   解析标志词串入题干尾部（§462/§475 同族）
 B   选择题出口后游离公式碎片（§193 式子塌陷落点，不单独出闸）
只读，不写库；输出题级台账 CSV。
"""
import sqlite3, re, csv, os, datetime, collections
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
EXP = os.path.join(ROOT, "data", "export")
IMG = re.compile(r'【IMG:[^】]*】')
TAG = re.compile(r'（\s*(20\d{2}|\d{2}-\d{2}|20\d{2}\s*[秋春上下]?)[·•\.]')
LEAD = re.compile(r'(典例|变式|例\s*\d|练习|巩固|拓展|训练|【[^】]*】|\d{1,3}[\.．、])')
ANL = re.compile(r'(本题考查|思路分析|思路解析|解析：|故选[:：]?|综上|综上所述|证明见解析|答案[:：])')
EXIT = re.compile(r'(（\s*）|\(\s*\))')
CN = re.compile(r'[一-鿿]'); CIRC = re.compile(r'[①②③④⑤⑥⑦⑧⑨⑩]')
MATH = re.compile(r'[△∠∥⊥√²³⁻⁺÷×≈≥≤≠°∘παβγθ𝑎-𝑧𝐴-𝑍𝛢-𝛩𝛼-𝜔⊙]')

def main():
    c = sqlite3.connect(r'file:%s?mode=ro' % DB, uri=True); c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT id,resource_id,seq,qtype,pickable,has_answer,stem,answer,analysis
                        FROM questions WHERE stem IS NOT NULL AND stem<>''""").fetchall()
    out = []
    for r in rows:
        s = IMG.sub('', r['stem']).strip()
        tags = list(TAG.finditer(s))
        tier = lead = off = ''
        if len(tags) >= 2:
            off = tags[1].start()
            pre = s[max(0, off-12):off]
            lead = bool(LEAD.search(pre))
            tier = 'C' if lead else "C'"
        elif ANL.search(s[-30:]):
            tier = 'D'
        elif r['qtype'] == 'choice':
            m = list(EXIT.finditer(s))
            if m:
                tail = s[m[-1].end():].strip().strip(' ，。、；：．.,:;')
                if tail and not CN.search(tail) and not CIRC.search(tail) and MATH.search(tail):
                    tier = 'B'
        if not tier: continue
        out.append((tier, lead, off, r, s))
    today = datetime.date.today().strftime('%Y%m%d')
    path = os.path.join(EXP, f'_d508_题干后部混入候选_{today}.csv')
    with open(path, 'w', newline='', encoding='utf-8-sig') as fp:
        w = csv.writer(fp)
        w.writerow(['档','rid','qid','seq','qtype','pickable','has_answer','answer',
                    '二标偏移','引导词','stem_tail','stem'])
        for tier, lead, off, r, s in sorted(out, key=lambda x: (x[0], -x[3]['pickable'])):
            w.writerow([tier, r['resource_id'], r['id'], r['seq'], r['qtype'], r['pickable'],
                        r['has_answer'], (r['answer'] or '').replace('\n', ' '), off,
                        'Y' if lead else '', s[-45:].replace('\n', ' '), s.replace('\n', ' ')])
    stat = collections.Counter((x[0], x[3]['pickable']) for x in out)
    for tier in ['C',"C'",'D','B']:
        n = sum(1 for x in out if x[0]==tier)
        p = sum(x[3]['pickable'] for x in out if x[0]==tier)
        print(f'{tier}: {n} 题 在池 {p}')
    print('写出', path)
    # 基线回归
    tot = c.execute("SELECT COUNT(*) n, SUM(pickable) p FROM questions").fetchone()
    print('基线 questions', tot['n'], '在池', tot['p'])

if __name__ == '__main__':
    main()

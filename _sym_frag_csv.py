# -*- coding: utf-8 -*-
"""纯符号残片 目视结论表 -> CSV"""
import os, sys, json, csv

BASE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(BASE, 'data', 'export', '_sym_frag_state.json')
OUT = os.path.join(BASE, 'data', 'export', u'纯符号残片目视核对_20261212.csv')

# 目视后确认「原卷有完整题面、只是抽取丢了题面」的（可重解析救回）
B = {292301, 292303, 292305, 292310, 292312,
     149685, 149686, 149687,
     241266, 241268, 241330, 241258, 241250,
     1603660, 1544297, 736369, 448786, 745780, 716972,
     559994, 559998, 559999, 560000, 460108, 751154,
     1544619, 1544620, 1544621, 562627, 1603660}


def main():
    st = json.load(open(STATE, encoding='utf-8'))
    rows = sorted(st.values(), key=lambda v: (v['kind'], v['rid'], v['id']))
    f = open(OUT, 'w', newline='', encoding='utf-8-sig')
    w = csv.writer(f)
    w.writerow([u'qid', u'卷ID', u'原卷题号', u'题型', u'类型', u'题干', u'原卷裁图',
                u'目视结论', u'依据/可见内容'])
    for v in rows:
        qid = v['id']
        if qid in B:
            verdict, why = u'原卷有题面，抽取丢了（可救）', u'原卷该处是完整题目，库里题干只剩划线/数字/符号'
        elif v.get('ok'):
            verdict, why = u'真残（答题栏/答案表/数据表）', u'原卷该处为答题格、答案数据、姓名栏或章节标题，无题面'
        else:
            verdict, why = u'真残（题号连排/纯符号，未裁出）', u'卷内没定位到题号，题干形态本身即为残片'
        w.writerow([qid, v['rid'], v['src_seq'] or v['seq'], v['qtype'], v['kind'],
                    v['stem'], v.get('img') or u'（未裁出）', verdict, why])
    f.close()
    print(OUT, len(rows))
    from collections import Counter
    print(Counter((u'可救' if v['id'] in B else (u'真残' if v.get('ok') else u'真残未裁')) for v in rows))


if __name__ == '__main__':
    main()

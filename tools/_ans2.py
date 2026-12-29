import csv, collections
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\答案未标记_分类清单_20261205.csv',encoding='utf-8-sig')))
by=collections.defaultdict(list)
for r in rows: by[r['分类']].append(r)
for k in ['A3_字母但非选择题','C2_长解答','B1_极短数字','B2_极短其它']:
    print('==',k)
    for r in by[k][:5]:
        print(' ',r['题型'],'|',r['卷名'][:28],'|',r['题干前60'][:40],'|答案:',r['答案前120'][:60])
print('== A3 题型分布',collections.Counter(r['题型'] for r in by['A3_字母但非选择题']).most_common())
print('== A3 答案分布',collections.Counter(r['答案前120'].strip() for r in by['A3_字母但非选择题']).most_common(5))
print('== B2 答案分布',collections.Counter(r['答案前120'].strip() for r in by['B2_极短其它']).most_common(8))

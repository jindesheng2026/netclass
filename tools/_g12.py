import csv,random
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\答案未标记_可回补_20261205.csv',encoding='utf-8-sig')))
random.seed(3)
for i,r in enumerate(random.sample(rows,20),1):
    print('%2d. #%s ans=%s' % (i,r['题id'],r['答案']))
    print('   Q:',r['题干'][:90])
    print('   A:',r['解析前200'][:110].replace('\n',' '))

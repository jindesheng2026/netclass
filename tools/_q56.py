import csv
rows=list(csv.DictReader(open(r'E:\jin\netclass\data\export\未标科目_剩余待人工_20261205.csv', encoding='utf-8-sig')))
print('卷', len(rows), '题', sum(int(r['题目数']) for r in rows), '有答案', sum(int(r['有答案数']) for r in rows))

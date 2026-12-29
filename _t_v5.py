import csv
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\根号重建v5_分式耦合_dry_20261212.csv', encoding='utf-8-sig')))
for r in rows:
    b = ' '.join((r['v5重建'] or '').split())
    print('s%-4s √%s cov%-5s %s %s' % (r['seq'], r['v5√数'], r['汉字覆盖'],
          '分式' if r['有分式结构'] == 'Y' else '    ', b[:120]))

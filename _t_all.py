import csv
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\根号重建_dry_20261212.csv', encoding='utf-8-sig')))
for i, r in enumerate(rows, 1):
    b = ' '.join((r['重建题干'] or '').split())
    print('%2d s%-4s √%s cov%-5s | %s' % (i, r['seq'], r['重建√数'], r['汉字覆盖'], b[:135]))

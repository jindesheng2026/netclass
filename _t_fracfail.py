import csv, re, sys
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\根号重建_dry_20261212.csv', encoding='utf-8-sig')))
print('总', len(rows))
for r in rows:
    cov = float(r['汉字覆盖'] or 0)
    if int(r['重建√数'] or 0) >= 1 and cov < 0.7:
        print('--- #%s 卷%s s%s 页%s √%s cov%.2f' % (r['qid'], r['rid'], r['seq'], r['page'], r['重建√数'], cov))
        print('  库:', ' '.join(r['原库题干'].split())[:130])
        print('  建:', ' '.join(r['重建题干'].split())[:130])

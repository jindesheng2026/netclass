p=r'E:\jin\netclass\_recut_apply.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""p = r'E:\\jin\\netclass\\data\\export\\回切入库台账_68卷_20261213.csv'
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['rid', '库题数_前', '可抽_前', 'resources.question_count', '库题数_后', '可抽_后', '有答案_后', 'status', 'count'])
    w.writerows(rows)""",
"""new = not os.path.exists(LEDGER)
with open(LEDGER, 'a', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    if new:
        w.writerow(['rid', '库题数_前', '可抽_前', 'resources.question_count', '库题数_后', '可抽_后', '有答案_后', 'status', 'count'])
    w.writerows(rows)""")
s=s.replace("print('台账:', p)","print('台账:', LEDGER)")
open(p,'w',encoding='utf-8').write(s); print('patched')

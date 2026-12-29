import csv,re,io,collections
rows=list(csv.DictReader(io.open(r'E:\jin\netclass\data\export\kp按节_扩词版映射_20261205.csv',encoding='utf-8-sig')))
CH=re.compile(r'第\s*[一二三四五六七八九十\d]+\s*章')
SEC=re.compile(r'(?<![\d.])\d{1,2}[.．]\d{1,2}(?![\d.])')
ch=sum(1 for r in rows if CH.search(r['卷名']) and not SEC.search(r['卷名']))
sec=sum(1 for r in rows if SEC.search(r['卷名']))
print('命中卷',len(rows),'| 卷名是整章(无节号)',ch,'| 卷名带节号',sec,'| 其余',len(rows)-ch-sec)
# 整章卷挂到单节的风险：同一章下命中不同节

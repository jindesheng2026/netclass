import io, re, os
rules = r'E:\jin\netclass\解析规则.md'
sec = r'E:\jin\netclass\data\export\_sec66.md'
add = io.open(sec, encoding='utf-8').read().rstrip()
body = io.open(rules, encoding='utf-8').read()
if '## 66. 全库答案形态体检' in body:
    body = re.sub(r'\n## 66\. 全库答案形态体检.*?(?=\n## |\Z)', lambda m: '\n' + add + '\n', body, flags=re.S)
else:
    body = body.rstrip() + '\n\n' + add + '\n'
io.open(rules, 'w', encoding='utf-8').write(body)
print('OK lines=%d' % (body.count('\n') + 1))

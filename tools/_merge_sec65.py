import io, os, re
root = r'E:\jin\netclass'
rules = os.path.join(root, '解析规则.md')
sec = r'E:\jin\netclass\data\export\_sec65.md'
with io.open(sec, encoding='utf-8') as f:
    add = f.read()
with io.open(rules, encoding='utf-8') as f:
    body = f.read()
# 幂等：已并入就替换旧 §65，避免重复追加
if '## 65. 20 卷批量重解析作业单' in body:
    body = re.sub(r'\n## 65\. 20 卷批量重解析作业单.*?(?=\n## |\Z)',
                  lambda m: '\n' + add.rstrip() + '\n', body, flags=re.S)
else:
    body = body.rstrip() + '\n\n' + add.rstrip() + '\n'
# 顶部执行顺序：补上卷型判定与差异对比两环
old = '执行顺序：**闸门 A（答案）→ 闸门 B（题号顺序）→ 切题 → 答案 → 质量门 → 闸门 C（与原卷对照）→ 入库**。'
new = ('执行顺序：**闸门 A（答案）→ 闸门 B（题号顺序）→ 卷型判定 → 切题 → 答案（抽取层过滤）→ 质量门 '
       '→ 闸门 C（与原卷对照）→ 闸门 D（与库差异）→ 闸门 E（入库）**。\n'
       '批量重解析（20 卷以上成批跑）一律走 **§65 作业单**；本节是单卷手工解析的通用流程，两者冲突时以 §65 为准。')
if old in body:
    body = body.replace(old, new)
else:
    print('WARN 执行顺序行未命中，未替换')
with io.open(rules, 'w', encoding='utf-8') as f:
    f.write(body)
print('OK lines=%d bytes=%d' % (body.count('\n') + 1, len(body.encode('utf-8'))))
print('sec65 at', body.find('## 65. 20 卷批量重解析作业单'))

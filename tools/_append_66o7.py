import io, sys
sys.stdout.reconfigure(encoding='utf-8')
P = r'E:\jin\netclass\解析规则.md'
TXT = '''
**66o.7 入库后必须补两个字段（否则卷进不了筛选）**
- `edition` 只能用 `data/unit_catalog.json` 里的标准键：人教版 / 北师大版 / 华东师大版 / 沪教版（五四制）/ 鲁教版（五四制）/ 沪科版 / 苏科版 / 青岛版 / 冀教版 / 湘教版 / 北京版 / 浙教版。卷名里的简称要先映射：`人教→人教版`、`北师版|北师→北师大版`、`华师版|华师大版→华东师大版`、`沪教54→沪教版（五四制）`、`沪科54→沪科版（五四制）`、`鲁教54|鲁教版→鲁教版（五四制）`。写成「人教」「北师版」这种，组卷按版本筛选时查不到卷，也匹配不到教材目录的章。
- `book_term` 取 `'上'` / `'下'`。按卷名判：含 `7上/七上/上学期` → `上`；`7下/七下/下学期` → `下`；卷名不含册次的（专题卷、模拟卷），从对应旧卷继承。空着等于在「七下」筛选里消失。
- 落库前核对：`SELECT edition,book_term FROM resources` 与 catalog 键 `学科|版本|年级|册次|章号` 能拼上，拼不上就是标错。
'''
p = io.open(P, 'a', encoding='utf-8')
cur = io.open(P, encoding='utf-8').read()
if '66o.7' not in cur:
    p.write(TXT); p.close(); print('已追加 66o.7')
else:
    p.close(); print('已存在')
print('行数:', len(io.open(P, encoding='utf-8').read().splitlines()))

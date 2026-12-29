import ast, io
p = r'E:\jin\netclass\app.py'
src = io.open(p, encoding='utf-8-sig').read()
ast.parse(src)
print('app.py 语法 OK，QC_NAMES 含 ans_paper:', "'ans_paper': '答案文件卷'" in src)

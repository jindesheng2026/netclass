import io,re,sys
sys.stdout.reconfigure(encoding="utf-8")
p=r"E:\jin\netclass\app.py"
s=io.open(p,encoding="utf-8-sig").read()
a="% (url_for('media', rid=rid, fn=name), _tw5))"
b="% (url_for('media', rid=rid, fn=name), _mid_w(_tw5)))"
n1=s.count(a); s=s.replace(a,b)
c="% int(w)"
d="% _mid_w(w)"
n2=s.count(c); s=s.replace(c,d)
io.open(p,"w",encoding="utf-8-sig").write(s)
print("替换 1:1宽度", n1, " 行内兜底", n2)
import ast; ast.parse(s); print("语法 OK")

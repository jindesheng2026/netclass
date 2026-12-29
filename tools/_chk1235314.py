import requests,re
s=requests.Session()
s.post("http://127.0.0.1:8000/login",data={"username":"web_t","password":"zhycsz59"})
h=s.get("http://127.0.0.1:8000/q/1235314").text
imgs=re.findall(r'<img[^>]+src="([^"]+)"',h)
print("图片数",len(imgs))
for i in imgs[:8]: print("  ",i)
print("是否含 wmf:", "wmf" in h)
# 抽查一张图能否取到
if imgs:
    r=s.get("http://127.0.0.1:8000"+imgs[0] if imgs[0].startswith("/") else imgs[0])
    print("首图 HTTP",r.status_code,len(r.content),"字节")

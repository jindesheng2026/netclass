import requests,re
s=requests.Session()
r=s.post('http://127.0.0.1:8000/login',data={'username':'web_t','password':'zhycsz59'},allow_redirects=True,timeout=30)
print('login',r.status_code,r.url)
h=s.get('http://127.0.0.1:8000/calc',timeout=60)
t=h.text
print('/calc',h.status_code,'长度',len(t))
print('分 组 字样出现',t.count('分 '),'','分组按钮',t.count('做第1组'))
for kw in ['暑假作业','口诀表+口算技巧']:
    i=t.find(kw)
    print(kw,'位置',i)
    if i>0: print('  片段:',re.sub(r'\s+',' ',t[max(0,i-260):i+200]))
# 开考 34052 第1组
p=s.post('http://127.0.0.1:8000/exam/start/paper/34052',data={'group':'1'},allow_redirects=True,timeout=120)
print('开考34052',p.status_code,p.url)
m=re.search(r'第\s*(\d+)\s*/\s*(\d+)\s*组',p.text)
print('组标记',m.group(0) if m else None)
cnt=len(re.findall(r'class="q(?:\s|")',p.text))
print('页面题块数(粗)',cnt)
n=re.findall(r'(\d+)\s*题',p.text)[:8]
print('题数提示',n)

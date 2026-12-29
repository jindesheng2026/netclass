import sys, re, os
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
import db
db.connect()
rows = db.qall("select id,name,path from resources where parse_msg='无卷型标记的文档，非试卷' and stage='初中'")
print('其他文档', len(rows))
CITY = re.compile(r'(北京|上海|天津|重庆|河北|山西|辽宁|吉林|黑龙江|江苏|浙江|安徽|福建|江西|山东|河南|湖北|湖南|广东|广西|海南|四川|贵州|云南|陕西|甘肃|青海|宁夏|新疆|内蒙古|西藏|深圳|广州|苏州|徐州|南京|无锡|常州|南通|扬州|盐城|杭州|宁波|温州|嘉兴|金华|台州|绍兴|郑州|洛阳|济南|青岛|潍坊|烟台|临沂|淄博|合肥|芜湖|福州|厦门|泉州|漳州|石家庄|唐山|保定|邯郸|沈阳|大连|鞍山|西安|咸阳|宝鸡|南昌|赣州|九江|南宁|柳州|桂林|昆明|曲靖|贵阳|遵义|太原|大同|哈尔滨|大庆|长春|呼和浩特|包头|兰州|天水|海口|三亚|乌鲁木齐|银川|西宁|湘西|张家界|永州|郴州|绵阳|儋州|黔东南|恩施|荆州|黄冈|十堰|衡阳|岳阳|株洲|常德|益阳|怀化|娄底|邵阳|湘潭|永州)')
miss=[]
for r in rows:
    m = CITY.search(r['name'] or '')
    if not m:
        miss.append((r, '无地名')); continue
    hit = db.q1("select id,name,question_count qn,answer_count an from resources where parse_status='parsed' and subject='语文' and name like ? and answer_count>=3 order by answer_count desc limit 1", ('%'+m.group(1)+'%',))
    if not hit: miss.append((r, m.group(1)))
print('有正本可对的:', len(rows)-len(miss), '；疑似无正本的:', len(miss))
for r,k in miss[:20]: print('   ', k, (r['name'] or '')[:50])

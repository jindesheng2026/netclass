# -*- coding: utf-8 -*-
import sys, re
sys.path.insert(0, r"E:\jin\netclass\tools")
import importlib.util
spec = importlib.util.spec_from_file_location("w3", r"E:\jin\netclass\tools\_wm_deep3.py")
# 直接复刻正则验证
P1 = re.compile(r'[ \t\n]*关注\s*[【\[@]?深圳初中生[】\]]?\s*(?:公\s*众\s*号)?[，,、]?\s*(?:获取更多[^。！!\n]{0,12}|获取)?[！!。]?')
P2 = re.compile(r'[ \t\n]*关注\s*[微]?\s*信?\s*公\s*众\s*号\s*[【\[@]?\s*深圳初中生\s*[】\]]?\s*(?:获取更多[^。！!\n]{0,12}|获取)?[！!。]?')
tests = [
 '热情赞美了泰山的高\n大雄伟气势和神奇秀丽的景色。 关注微信公众号@深圳初中生获取岱宗夫如何，齐鲁青未了。\n以设问',
 '痛切地传达了诗人忧国伤时的感情。 关注微信公\n众号@深圳初中生获取感时花溅泪，恨别鸟惊心。\n通常',
 '自从……的时候起；既然；由于\n关注【深圳初中生】公众号，获取更多中考升学信息！\n②realize',
 '分析：“I”(主语)。\n关注微信公众号@深圳初中生获取更多初中资料！\n③keen',
]
for t in tests:
    for i, P in enumerate((P1, P2), 1):
        ms = [m.group(0) for m in P.finditer(t)]
        if ms:
            print("P%d 匹配: %r" % (i, ms))
    print("---")

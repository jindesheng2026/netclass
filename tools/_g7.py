import sys
sys.path.insert(0, r'E:\jin\netclass')
import pick_rules, db
print('stage_where:', pick_rules.stage_where(pick_rules.parse_stages('小学,初中')))
print('parse all ->', pick_rules.parse_stages('all'))
import app as A
with A.app.test_request_context('/'):
    print('pool_stages =', A.pool_stages())
    print('junk_where 条数 =', len(A.junk_where()), '| 末条 =', A.junk_where()[-1])
    qs = A.pick_questions(1, '八年级', '数学', '', 10, '')
    print('抽题 10 ->', len(qs), '首题 id', qs[0]['id'] if qs else None)
    qs2 = A.pick_questions(1, '高二', '数学', '', 10, '')
    print('高二抽题（应 0）->', len(qs2))
w = ' AND '.join(pick_rules.QUERY_WHERE) + ' AND ' + pick_rules.stage_where(('小学','初中'))
print('池（切池后）', db.q1("SELECT COUNT(*) c FROM questions q JOIN resources r ON r.id=q.resource_id WHERE "+w)['c'])

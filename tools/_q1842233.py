# -*- coding: utf-8 -*-
import sqlite3
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
con.row_factory = sqlite3.Row
print('同目录/同名的「每日一练」卷:')
for r in con.execute("""SELECT id, name, ext, question_count, grade, subject, parse_status
                        FROM resources WHERE name LIKE '%每日一练%' ORDER BY id"""):
    print(' ', r['id'], r['name'], r['ext'], '题', r['question_count'], r['grade'], r['subject'], r['parse_status'])
print('\n卷 731115 的全部题:')
for q in con.execute("SELECT id, seq, qtype, stem, answer, analysis FROM questions WHERE resource_id=731115 ORDER BY seq"):
    print('\n#%s seq%s %s' % (q['id'], q['seq'], q['qtype']))
    print('   stem:', (q['stem'] or '')[:100].replace('\n', ' '))
    print('   ans :', (q['answer'] or '')[:60].replace('\n', ' '))
    print('   ana :', (q['analysis'] or '')[:60].replace('\n', ' '))
print('\n该题的 quality_flags:')
for f in con.execute("SELECT flag, sev, detail, source, active FROM quality_flags WHERE qid=1842233"):
    print(' ', dict(f))

import sqlite3, re
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
IPA = re.compile(r"\[[^\]\n]{0,26}[ˈˌəɪʊæɑɔɜθðʃʒŋːɒʌ][^\]\n]{0,26}\]")
for qid in (639507, 639443, 1486665, 636824):
    s = c.execute("select stem from questions where id=?", (qid,)).fetchone()[0]
    print("=" * 20, qid, len(s))
    print(s[:700].replace("\n", " / "))
    print("  IPA 命中:", IPA.findall(s)[:6])

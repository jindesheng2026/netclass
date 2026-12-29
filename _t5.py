import sys; sys.path.insert(0, r"E:\jin\netclass")
import qa
print(qa.check_q({"stem":"…（） 【IMG:a.png】【IMG:b.png】【IMG:c.png】【IMG:d.png】\nA． B． C． D．","options":"[]"}))
print(qa.check_q({"stem":"…（） 【IMG:a.png】【IMG:b.png】\nA． B． C． D．","options":"[]"}))

import json,sys
from collections import Counter
t=open(sys.argv[1]).read(); d=json.loads(t); d=d.get("result",d)
if isinstance(d,str): d=json.loads(d)
json.dump(d,open(sys.argv[2],"w"),indent=1,ensure_ascii=False)
print(len(d),Counter(x["verdict"] for x in d),"follows",Counter(x["real_code_follows_the_rule"] for x in d),"tests ok",sum(x["passes_on_plain"] and x["fails_on_changed"] for x in d),Counter(x["severity"] for x in d))
for x in d: print(f"\n[{x['id']}] {x['verdict']} | {x['severity']} | follows={x['real_code_follows_the_rule']} plain={x['passes_on_plain']} changed={x['fails_on_changed']} | same: {x['same_gap_as'][:80]}\n  {x['evidence'][:260]}\n  NOTE {x['note'][:650]}")

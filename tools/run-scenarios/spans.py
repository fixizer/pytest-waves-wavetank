import re,sys
p=sys.argv[1]
ctx=int(sys.argv[2]) if len(sys.argv)>2 else 200
txt=open(p).read().split('\n')
for i,line in enumerate(txt):
    if line.startswith('@@'):
        print('\n'+line[:24]); continue
    if i<5: continue
    spans=[(m.start(),m.end()) for m in re.finditer(r'\[-.*?-\]|\{\+.*?\+\}',line,flags=re.S)]
    if not spans:
        continue
    merged=[]
    for s,e in spans:
        if merged and s-merged[-1][1]<ctx: merged[-1]=(merged[-1][0],e)
        else: merged.append((s,e))
    for s,e in merged:
        print('   ...'+line[max(0,s-ctx):min(len(line),e+ctx//2)]+'...')
        print()

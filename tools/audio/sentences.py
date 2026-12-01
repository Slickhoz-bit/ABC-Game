import json,re,collections
from inventory import S
split=lambda s:[x for x in re.split(r'(?<=[.!?])\s+',s) if x]
uniq=collections.defaultdict(set)
for c,v in S.items():
    for s in v:
        for x in split(s): uniq[x].add(c)
def tmpl(x): return re.sub(r'\d+','#',x)
T=collections.Counter(tmpl(x) for x in uniq)
print('unique sentences after splitting at . ! ?:',len(uniq),'chars',sum(map(len,uniq)))
for t,n in T.most_common(25): print(f'{n:5d}  {t}')
json.dump(sorted(uniq),open('sentences.json','w'),indent=0)

"""Enumerate every distinct spoken sentence string in Bright Steps (mirrors web/index.html templates)."""
import itertools, json, re
from collections import defaultdict
S=defaultdict(set)   # category -> set of strings
def add(cat,s): S[cat].add(s)
# ---------- fixed ----------
FIXED=['Watch how to write it. Start at the green dot.','Yes! Great listening.','You got it! You listened carefully.','Yes! You looked closely.','There it is!',
'You heard every sound!','Great building, sound by sound!','You worked it out!','You kept trying and built it!','Almost! Listen to each sound.',
'Read the word. Then tap its picture. Tap a letter to hear its sound.','You read every sound.','You kept looking at every letter.',
'Tap Roll to start your trip!','How many dots in all?','How many dots?',"Let's look again and count.","Now let's check by counting.",'Tap the next square.',
"Let's count them all.","Let's count the ones that are left.",'Pick a game! Letter Lab, Word Builder, Number Path, or Story Math.',
'Great practicing! You can play again, or take a break.','You worked hard and finished every step! Amazing.']
for f in FIXED: add('fixed',f)
# letter carrier fragments (around recorded letter clips)
for f in ['This is the letter','It says','Write the letter','with your finger. It says','Nice writing! You made the letter','Which letter says','Find the letter','That one is','Listen for','says']: add('letter-carriers',f)
KW='sun apple tiger pig insect nose moon dog goat octopus cat key egg umbrella rabbit hat bus fish lion jet van web fox yam zebra queen'.split()
for w in KW[:-3]: add('letter-keyword',f'like {w}.')
add('letter-keyword','like at the end of fox.'); add('letter-keyword','like yam.'); add('letter-keyword','like zebra.'); add('letter-keyword','like queen.')
# ---------- words ----------
WL=[['cat','hat','bat','map','can','van','cap','rat','pan','man'],['pig','pin','bin','kid','lip','six'],['dog','hog','fox','box','cop'],['bug','bus','cup','sun','nut','tub'],['hen','ten','pen','net','jet','bed','web','red']]
allw=[w for l in WL for w in l]
def diff1(a,b): return sum(x!=y for x,y in zip(a,b))==1
for w in allw:
    add('word',f'Build the word {w}.'); add('word',f'{w}.'); add('word',f'{w}!')
    add('word',f"That's {w}. Look at every letter. Let's sound it out.")
for lst in WL+[allw]:
    for a in lst:
        for b in lst:
            if a!=b and diff1(a,b): add('word-chain',f'This says {a}. Tap a letter to take it out, and change it to make {b}.')
# ---------- numbers ----------
NLV=[(10,3,1),(10,6,1),(20,6,1),(30,6,1),(50,6,2),(100,6,2)]
for n in range(1,101): add('count-number',str(n))
for lvl,(end,die,dice) in enumerate(NLV):
    tots=range(dice,die*dice+1)
    for t in tots:
        add('num',f'{t} dots.'); add('num',f"That's it! {t}.")
        add('num',f"Yes! You saw {t} {'dot' if t==1 else 'dots'}{' in all' if dice>1 else ''}.")
    for p in range(0,end):
        add('num-pos', 'Tap Roll to start your trip!' if p==0 else f"You're on {p}. Tap Roll!")
        for t in tots:
            tgt=min(p+t,end)
            if lvl>=2 and p>0 and p+t<=end:
                add('num-pos',f"You're on {p}. You need to move {t}. Where will you land?")
                add('num-pos',f"Let's count on from {p}.")
                add('num-pos',f"Yes! {p} and {t} more is {tgt}. Let's check by counting.")
            add('num-pos',f'Now move {t}. Start at 1 and tap each square.' if p==0 else f"You're on {p}. Count on {t}! Tap the next squares.")
            if tgt==end: add('num-pos',f'You made it all the way to {end}! Next time we start a new trip.')
            else: add('num-pos',f'You landed on {tgt}!')
# ---------- story math ----------
TH=[dict(one='bird',many='birds',place='on the branch',c1='flies over',cn='fly over',l1='flies away',ln='fly away'),dict(one='duck',many='ducks',place='in the pond',c1='swims over',cn='swim over',l1='swims away',ln='swim away'),dict(one='bug',many='bugs',place='on the leaf',c1='crawls over',cn='crawl over',l1='crawls away',ln='crawl away'),dict(one='fish',many='fish',place='in the water',c1='swims over',cn='swim over',l1='swims away',ln='swim away')]
nn=lambda T,n:f"{n} {T['one'] if n==1 else T['many']}"; be=lambda n:'is' if n==1 else 'are'
items=[]
for a in range(1,5):
    for b in range(1,6-a): items.append(dict(type='add',a=a,b=b,ans=a+b))
for a in range(2,6):
    for b in range(1,a): items.append(dict(type='sub',a=a,b=b,ans=a-b))
for t in range(2,6):
    for hd in range(1,t): items.append(dict(type='miss',t=t,v=t-hd,ans=hd))
for a in range(4,9):
    for b in range(1,min(4,10-a)+1): items.append(dict(type='on',a=a,b=b,ans=a+b))
for t in range(6,11):
    for hd in range(2,min(5,t-1)+1): items.append(dict(type='miss',t=t,v=t-hd,ans=hd))
for n in range(2,10): items.append(dict(type='dbl',a=n,b=n,ans=2*n))
for a in range(7,10):
    for b in range(11-a,10): items.append(dict(type='ten',a=a,b=b,ans=a+b))
items=[json.loads(s) for s in sorted({json.dumps(i,sort_keys=True) for i in items})]
def story(it,T):
    a,b=it.get('a'),it.get('b');ty=it['type']
    if ty=='add': return [f"{nn(T,a)} {be(a)} {T['place']}.", f"{b} more {T['one'] if b==1 else T['many']} {T['c1'] if b==1 else T['cn']}.", f"How many {T['many']} now?"]
    if ty=='sub': return [f"{nn(T,a)} {be(a)} {T['place']}.", f"{b} {T['l1'] if b==1 else T['ln']}.", "How many are left?"]
    if ty=='miss': return [f"There are {nn(T,it['t'])}.","Some are hiding under the leaf.",f"You can see {it['v']}.","How many are hiding?"]
    if ty=='on': return [f"{nn(T,a)} {be(a)} in the box.", f"{b} more {T['one'] if b==1 else T['many']} {T['c1'] if b==1 else T['cn']}.","How many in all?"]
    if ty=='dbl': return [f"{a} {T['many']} here and {a} {T['many']} there.","How many in all?"]
    return [f"{a} {T['many']} and {b} more.","Fill up the ten first!","How many in all?"]
def sentence(it):
    if it['type']=='sub': return f"{it['a']} take away {it['b']} leaves {it['ans']}."
    if it['type']=='miss': return f"{it['v']} and {it['ans']} make {it['t']}."
    return f"{it['a']} and {it['b']} make {it['ans']}."
storysent=set()
for it in items:
    for T in TH:
        add('story-whole',' '.join(story(it,T)))
        for s in story(it,T): storysent.add(s)
    sn=sentence(it); add('math-feedback',f"That's it! {sn}")
    pr={'add':f"Yes! {sn} You counted carefully.",'on':f"Yes! You counted on from {it.get('a')}. {sn}",'sub':f"Yes! {sn}",'miss':f"Yes! {sn} You found the missing part.",'dbl':f"Yes! {sn} That's a double!",'ten':f"Yes! You made a ten first. {sn}"}[it['type']]
    add('math-feedback',pr)
    ty=it['type']
    if ty=='miss': add('math-hint',f"Think: {it['v']} and how many more make {it['t']}? Start at {it['v']}, and count on."); add('math-hint',f"We counted on {it['ans']} more.")
    if ty=='on': add('math-hint',f"There are {it['a']} in the box. Start at {it['a']}, then count on.")
    if ty=='dbl': add('math-hint',f"Start at {it['a']}, then count on.")
    if ty=='ten':
        need=10-it['a']; add('math-hint',f"{it['a']} needs {need} more to make ten. Let's move {need} over."); add('math-hint',f"{it['a']} and {need} make ten. Ten and {it['b']-need} more is {it['ans']}.")
# step-complete "Next up"
talks=['four new letters']+[f"{n.lower()}, like {e}" for n,e in [['Short a words','cat'],['Short i words','pig'],['Short o words','dog'],['Short u words','bug'],['Short e words','hen'],['Mixed short words','all of them']]]+['the '+n.lower() for n in ['Path to 10, small dice','Path to 10','Path to 20','Path to 30','Path to 50, two dice','Path to 100, two dice']]+['adding up to 5','taking away','finding the missing part','counting on','missing parts up to 10','doubles and making ten']
for t in talks: add('step-complete',f'You worked hard and finished a step! Next up: {t}.')
if __name__=='__main__':
    tot=0;chars=0
    for c,v in S.items(): n=len(v);tot+=n;cc=sum(len(x) for x in v);chars+=cc;print(f'{c:18s} {n:5d} strings  {cc:7d} chars')
    print('TOTAL',tot,'strings',chars,'chars')
    print('story problems (math items):',len(items),' x4 animals =',len(items)*4,' distinct story sentences if split:',len(storysent))
    json.dump({k:sorted(v) for k,v in S.items()},open('inventory.json','w'),indent=1)

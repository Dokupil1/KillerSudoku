import json,random,operator,statistics,csv
from collections import Counter
from pathlib import Path
def norm(x):
 d={};return bytes(d.setdefault(c,len(d)) for c in x)
def trans(i,t):
 r,c=divmod(i,9)
 if t&1:r,c=c,r
 return (8-r if t&2 else r)*9+(8-c if t&4 else c)
maps=[operator.itemgetter(*(trans(i,t) for i in range(81))) for t in range(8)]
def key(a):return min(norm(f(a)) for f in maps)
def ratings(file):
 return {i:(t,n,*v) for i,t,n,*v in (map(int,row.split()) for row in open(file))}
base=ratings('baseline')
ids=[int(l.split()[0]) for l in open('../forge/selected')]
bank=json.load(open('../forge/bank.json'))
for l in range(4,10):print('old',l+1,Counter(base[i][0] for i in ids[l*5000:(l+1)*5000]))
layouts=set();grids=set()
for group in bank:
 for s in group:
  layouts.add(key(s[81:]));grids.add(key(s[:81]))
scores=ratings('scores')
bands={i:[] for i in range(2,6)}
for line in open('strong'):
 fields=line.split()
 i,left,r,steps,slack=map(int,fields[:5]);stage,n,*v=scores[i]
 if stage<2:continue
 size=len(fields)-6
 score=10*r+7*n+v[stage-1]*.35+sum(v)*.065+(30-size)*13+steps*.12
 bands[stage].append((score,i,line))
alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmn'
out=csv.writer(open('audit.csv','w'));out.writerow('level index id stage cycles slack0 slack1 slack2 slack3 slack4 score'.split())
for t in bands:
 count=15000 if t==5 else 5000
 rows=[]
 for score,i,line in sorted(bands[t],reverse=True):
  _,_,r,_,_,solution,*cs=line.split()
  a=[None]*81
  for k,c in enumerate(cs):
   for p in range(0,len(c),2):a[int(c[p:p+2])]=alphabet[k]
  layout=key(a);grid=key(solution)
  if layout in layouts or grid in grids:continue
  layouts.add(layout);grids.add(grid)
  rows.append((solution+''.join(a),i,score,len(cs),int(r)))
  if len(rows)==count:break
 assert len(rows)==count
 for j in range(0,count,5000):
  level=10-j//5000 if t==5 else t+3
  batch=rows[j:j+5000];random.Random(712+level).shuffle(batch)
  bank[level-1]=[row[0] for row in batch]
  print('new',level,'stage',t,'median cages, rounds, score, pre-stall excess',*[statistics.median(x[k] for x in batch) for k in (3,4,2)],statistics.median(scores[x[1]][t+1] for x in batch))
  for num,(_,i,sc,_,_) in enumerate(batch):out.writerow([level,num,i,*scores[i],round(sc,2)])
Path('bank2.json').write_text(json.dumps(bank,separators=(',',':')))

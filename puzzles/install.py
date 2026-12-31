"""Install Cagework's second puzzle bank after selection.py. No network needed."""
from pathlib import Path
import base64,hashlib,json,lzma
root=Path("CageworkBeta")
source=root/"web-source/src/lib/killer"
old=(source/"puzzles.json").read_bytes()
data=json.loads(old)
raw=lzma.decompress(base64.b64decode(Path(__file__).with_name("expert.xz.b64").read_bytes())).decode("ascii")
assert len(raw)==30000*162
rows=[raw[i:i+162] for i in range(0,len(raw),162)]
data[4:]=[rows[i:i+5000] for i in range(0,len(rows),5000)]
bank=json.dumps(data,separators=(',',':')).encode()
if hashlib.sha256(bank).hexdigest()!="dc79bab21cb8515a42e2eee0b262c9ec15c99432af710d2f9017fcbc91ff5270":
    raise ValueError("Unexpected bank")
def update(s,a,b):
    if s.count(a)!=1: raise ValueError("Expected a single match: "+a[:45])
    return s.replace(a,b)
def labels(s,i):
    a=f'{i}<5?"Cage combinations and pairs":{i}===5?"Locked cage digits":"45 rule and cage deductions"'
    b='["Two-cell sums","Three-cell sums","Four-cell sums","Linked regions","Advanced region sums","Expert region sums"]['+i+'-4]'
    return update(s,a,b)
for folder in [root/"www",root/"ios/App/App/public"]:
    p=folder/"game.js"
    script=update(p.read_text(),old.decode(),bank.decode())
    script=update(script,'`cw1-${a+1}', '`cw${a>=4?2:1}-${a+1}')
    p.write_text(labels(script,'e'))
for name in ["bank.ts","engine.ts"]:
    p=source/name
    p.write_text(labels(p.read_text(),'i') if name=='engine.ts' else update(p.read_text(),'`cw1-${level+1}', '`cw${level>=4?2:1}-${level+1}'))
(source/"puzzles.json").write_bytes(bank)
print("Cagework bank v2 verified: 20,000 original, 30,000 new puzzles")

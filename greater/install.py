"""Apply the Greater Than release after release/install.py."""
from pathlib import Path
import hashlib,base64,lzma,json,subprocess
here=Path(__file__).resolve().parent
app=Path("CageworkBeta")
web=app/"web-source"
lib=web/"src/lib/killer"
def unpack(name):
    return lzma.decompress(base64.b64decode(b"".join(p.read_bytes() for p in sorted(here.glob("gt.part*"))) if name=="bank" else (here/(name+".xz.b64")).read_bytes()))
bank=unpack("bank")
assert hashlib.sha256(bank).hexdigest()=="226f470dc1e95b35f56ab3b7d0cd8e9443f3a54af58b16aafe321977cce3ec02"
assert list(map(len,json.loads(bank)))==[8334,8334,8333,8333,8333,8333]
js=unpack("ui").replace(b'__gt__',bank).replace(b'__puzzles__',(lib/"puzzles.json").read_bytes())
assert hashlib.sha256(js).hexdigest()=="667b8878174751eea649edeb397c38a408e612c4be45471425fc5695bc6befed"
# Free release. Remove both tip controls and the associated copy after verifying the bundle.
def strip_tips(js):
    start=js.index(b'function SH(){')
    end=js.index(b'function VH(){',start)
    js=js[:start]+js[end:]
    start=js.index(b',(0,R.jsx)("p",{children:(0,R.jsx)("strong",{children:"Buy Michael a Coffee')
    end=js.index(b',(0,R.jsx)(SH,{})',start)
    assert js.count(b',(0,R.jsx)(SH,{})')==2
    js=(js[:start]+js[end:]).replace(b',(0,R.jsx)(SH,{})',b'')
    js=js.replace(b' Apple processes voluntary tips. Cagework verifies purchases on your device and does not receive your payment details.',b'')
    assert b'cageworkTips' not in js and b'leave a tip' not in js and b'cageworks2@gmail.com' in js
    return js
js=strip_tips(js)
css=web/"src/styles.css"
old=css.read_bytes()
subprocess.run(["patch","-p1","-F","0","-i",str(here/"upgrade.patch")],cwd=web,check=True)
assert css.read_bytes().startswith(old)
(lib/"gt.json").write_bytes(bank)
(lib/"greater.ts").write_bytes((here/"greater.ts").read_bytes())
for folder in [app/"www",app/"ios/App/App/public"]:
    (folder/"game.js").write_bytes(js)
    with (folder/"game.css").open("ab") as out:out.write(css.read_bytes()[len(old):])
project=app/"ios/App/App.xcodeproj/project.pbxproj"
src=project.read_text()
assert "MARKETING_VERSION = 1.0;" in src
project.write_text(src.replace("MARKETING_VERSION = 1.0;","MARKETING_VERSION = 2.0;"))
print("Cagework 2.0 verified with 50,000 Greater Than puzzles")
# Keep the original Capacitor view without the StoreKit bridge.

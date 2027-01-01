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
assert hashlib.sha256(js).hexdigest()=="4ed304b09f6fbf6758d10d2b41968842c0d680b4f5a672d4e05111dbfe5ea04e"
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
(app/"ios/App/App/CapacitorView.swift").write_bytes((here/"CapacitorView.swift").read_bytes())

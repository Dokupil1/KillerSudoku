"""Install the selection UI and matching sources after puzzles/install.py."""
from pathlib import Path
import base64, hashlib, lzma, subprocess

here = Path(__file__).resolve().parent
root = Path("CageworkBeta")
web = root / "web-source"
css = web / "src/styles.css"
before = css.read_bytes()
subprocess.run(["patch", "-p1", "-F", "0", "-i", str(here / "ui.patch")], cwd=web, check=True)
extra = css.read_bytes()[len(before):]
assert css.read_bytes().startswith(before) and b"monochrome" in extra
bank = (web / "src/lib/killer/puzzles.json").read_bytes()
code = lzma.decompress(base64.b64decode((here / "game.xz.b64").read_bytes()))
assert code.count(b"__CAGEWORK_BANK__") == 1
code = code.replace(b"__CAGEWORK_BANK__", bank)
assert hashlib.sha256(code).hexdigest() == "1c62ecd17b45b23a106e5c968948b7eabf1cda0d09bd0c9f3ce4538b5489acf3"
for folder in [root / "www", root / "ios/App/App/public"]:
    (folder / "game.js").write_bytes(code)
    with (folder / "game.css").open("ab") as out:
        out.write(extra)
print("Verified Cagework welcome and advanced guides")

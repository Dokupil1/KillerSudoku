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
assert hashlib.sha256(code).hexdigest() == "77c029e5d8aa1f03696bcf4e023279581109bdcf706f6ca3d018947290334edd"
for folder in [root / "www", root / "ios/App/App/public"]:
    (folder / "game.js").write_bytes(code)
    with (folder / "game.css").open("ab") as out:
        out.write(extra)
print("Verified Cagework keypad, preferences, tools, cage notes and multi-cell update")

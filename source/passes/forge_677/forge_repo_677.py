"""Writes The Forge 677 into its four repositories: the page, BUILD_INFO.txt with its fingerprints, the README's opening and the Fire
app's version; the Mac project gets the quick page and its text parts, as 668 to 671 did.
usage: forge_repo_677.py THE_FORGE.html FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE
Each argument after the page is a copy of that repository's files (at least those named below). Since 27 December 2026 it uses The
Forge's own helpers, kept in this repository: the quick page (../forge_644/forge_quick_split.py) and the fingerprints
(../../security/fingerprint.py). It reads nothing of another app. What is new in 677 is read from notes_677.txt beside this script.
The notices do not change in 677. Each change is found once, or the script stops; it may run again."""
import json, os, re, shutil, subprocess, sys, textwrap

if len(sys.argv) != 6:
    sys.exit(__doc__)
page, win, ios, mac, fire = sys.argv[1:6]
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
t = open(page, encoding="utf-8").read()
if ('pass:"677"' not in t or 'id="forge-bi-meta"' not in t or 'id="forge-own-names"' not in t or 'function biHost(' not in t or 'id="cd-page-css"' not in t
        or 'id="fg-door-674-css"' not in t or 'id="qsc-sky-data"' not in t
        or 'id="forge-quiet-place-lake"' not in t):
    raise SystemExit("give the full 677 page (the_forge.html, carrying its apps)")
if len(t.encode("utf-8")) > 100 * 1000 * 1000:
    raise SystemExit("the full page is too near GitHub's limit for one file")
if "def _has_custom_icon(" not in open(os.path.join(mac, "Mac project", "the_forge_app.py"), encoding="utf-8").read():
    raise SystemExit("the Mac project's the_forge_app.py has lost its icon check (forge_668/forge_icon_668.py)")
meta = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', t, re.S).group(1))
V = {a["key"]: a["version"] for a in meta["apps"]}
notes = " ".join(open(os.path.join(HERE, "notes_677.txt"), encoding="utf-8").read().split())
if not notes or "TODO" in notes:
    raise SystemExit("notes_677.txt: say what is new in 677 first")
CARRY = " The full page carries Ingenium %s, Carpe Diem %s and Inkwell %s." % (V["ingenium"], V["cd"], V["inkwell"])


def new_block():
    return "\n".join(textwrap.wrap("New in 677. " + notes + CARRY, 72)) + "\n\nNew in 676, the build before."


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) == 0 and b in s:
            continue  # written by an earlier run of this script (the page given again)
        if s.count(a) != 1:
            raise SystemExit("%s: %r not found once" % (path, a[:60]))
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)


def build_info(path):
    s = open(path, encoding="utf-8").read()
    s, n1 = re.subn(r"^Pass: 676$", "Pass: 677", s, count=1, flags=re.M)
    s, n2 = re.subn(r"^Stamp: 9t08$", "Stamp: 9t09", s, count=1, flags=re.M)
    s, n3 = re.subn(r"^Build: \d{4}-\d{2}-\d{2}$", "Build: 2027-01-01", s, count=1, flags=re.M)
    if (n1, n2, n3) != (1, 1, 1) and "Pass: 677" not in s:
        raise SystemExit("%s: its Pass, Stamp or Build line was not found once" % path)
    open(path, "w", encoding="utf-8", newline="").write(s)


HEAD = ("Build 676 (9t08), 2026-12-30. Made by The Forge, 30 December 2026.", "Build 677 (9t09), 2027-01-01. Made by The Forge, 1 January 2027.")


def readme(path):
    edit(path, [HEAD, ("New in 675, the build before.", "New in 675."), ("New in 676.", new_block())])


shutil.copyfile(page, os.path.join(win, "the_forge.html"))
build_info(os.path.join(win, "BUILD_INFO.txt"))
readme(os.path.join(win, "README.txt"))
for rel in ("www/the_forge.html", "iphone-ipad/TheForge/www/the_forge.html"):
    shutil.copyfile(page, os.path.join(ios, rel))
build_info(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"))
readme(os.path.join(ios, "iphone-ipad", "README.txt"))
subprocess.check_call([sys.executable, "-I", os.path.join(SRC, "passes", "forge_644", "forge_quick_split.py"), page, os.path.join(mac, "Mac project")])
build_info(os.path.join(mac, "Mac project", "BUILD_INFO.txt"))
readme(os.path.join(mac, "Mac project", "README.txt"))
for rel in ("the_forge.html", "app/src/main/assets/the_forge.html"):
    shutil.copyfile(page, os.path.join(fire, rel))
build_info(os.path.join(fire, "BUILD_INFO.txt"))
edit(os.path.join(fire, "README.txt"), [HEAD])
edit(os.path.join(fire, "app", "build.gradle"), [("versionName '676'", "versionName '677'")])
sys.path.insert(0, os.path.join(SRC, "security"))
import fingerprint
fingerprint.write(os.path.join(win, "BUILD_INFO.txt"), ["the_forge.html"])
fingerprint.write(os.path.join(mac, "Mac project", "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts"])
fingerprint.write(os.path.join(fire, "BUILD_INFO.txt"), ["the_forge.html", "app/src/main/assets/the_forge.html"])
fingerprint.write(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"), ["TheForge/www/the_forge.html"])
print("The Forge 677 written into", win, ios, mac, "and", fire)

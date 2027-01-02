"""Writes The Forge 681 into its four repositories, each in the form forge_parts.py names: the quick page, the apps it carries beside
it in parts (a part longer than 90 MB in pieces) and parts.json; BUILD_INFO.txt with its fingerprints, the README's opening, the Fire
app's version, and forge_parts.py itself, which each device's build runs to make what its app needs (forge_ci_678.py adds those steps).
usage: forge_repo_681.py OUT_DIR OP_DIR FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE
OP_DIR is forge_op_681.py's copy (679's step; The Offline Project 20 in 681) of The Offline Project (the_offline_project, with op_files.json), laid beside the page where each
build reads it: at the top of Forge-windows, in Mac project, in app/src/main/assets and in iphone-ipad/TheForge/www (not in the
copies at the top of Forge-Fire and The-forge-IOS, which no build reads), each with check_op.py, which every build runs.
OUT_DIR is forge681.py's: OUT_DIR/the_forge.html (the full page) and OUT_DIR/repository (its quick page and the_forge_parts). Each
argument after it is a copy of that repository's files (at least those named below). It uses only The Forge's own helpers, kept in
this repository: forge_parts.py beside this script and the fingerprints (../../security/fingerprint.py). It reads nothing of another
app. What is new in 681 is read from notes_681.txt beside this script. The notices and the workflows do not change in 681. Each change is found once,
or the script stops; it may run again.

Where each repository keeps the page and its parts, and what its build makes of them:
  Forge-windows   the_forge.html and the_forge_parts/ at the top: the build makes the full page again (join), then its own parts
  Forge-Mac       Mac project/the_forge.html and Mac project/the_forge_parts/: the build makes each part whole (whole)
  The-forge-IOS   iphone-ipad/TheForge/www/ holds the quick page with the parts beside it in the same folder, because the app looks
                  up only the last name of what the page asks for (ShellSchemeHandler.swift): the build makes each part whole there.
                  The copy at the top, www/, is kept the same way.
  Forge-Fire      app/src/main/assets/the_forge.html and app/src/main/assets/the_forge_parts/: the build makes each part whole.
                  The copy at the top, the_forge.html and the_forge_parts/, is kept the same way.
Each piece is copied into place (679: never a hard link, so a later run of the pass cannot change a repository's copy by
itself); git keeps a piece found in two places of one repository once."""
import hashlib, json, os, re, shutil, subprocess, sys, textwrap

if len(sys.argv) != 7:
    sys.exit(__doc__)
out_dir, op_dir, win, ios, mac, fire = sys.argv[1:7]
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
PARTS_PY = os.path.join(HERE, "forge_parts.py")
FULL = os.path.join(out_dir, "the_forge.html")
QUICK = os.path.join(out_dir, "repository", "the_forge.html")
PARTS = os.path.join(out_dir, "repository", "the_forge_parts")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")

t = open(FULL, encoding="utf-8").read()
if ('pass:"681"' not in t or 'id="forge-679-op"' not in t or 'id="forge-bi-clavis"' not in t or 'id="forge-bi-meta"' not in t or 'id="forge-own-names"' not in t or 'function biHost(' not in t
        or 'id="cd-page-css"' not in t or 'id="fg-door-674-css"' not in t or 'id="qsc-sky-data"' not in t
        or 'id="forge-quiet-place-lake"' not in t):
    raise SystemExit("give the directory forge681.py wrote for 681 (its the_forge.html is the full 681 page)")
m = re.search(r'window\.CD_BUILD=\{date:"(\d{4})-(\d{2})-(\d{2})",pass:"681",stamp:"9t13"\}', t)
if not m:
    raise SystemExit("the 681 page names no date of its own (window.CD_BUILD)")
DATE = "%s-%s-%s" % m.groups()
LONG = "%d %s %s" % (int(m.group(3)), MONTHS[int(m.group(2)) - 1], m.group(1))
meta = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', t, re.S).group(1))
V = {a["key"]: a["version"] for a in meta["apps"]}
lst = json.load(open(os.path.join(PARTS, "parts.json"), encoding="utf-8"))
h = hashlib.sha256()
with open(FULL, "rb") as f:
    for b in iter(lambda: f.read(1 << 20), b""):
        h.update(b)
if lst["page"]["sha256"] != h.hexdigest() or lst["page"]["size"] != os.path.getsize(FULL):
    raise SystemExit("the parts in OUT_DIR/repository are not those of OUT_DIR/the_forge.html")
subprocess.check_call([sys.executable, "-I", PARTS_PY, "check", QUICK, PARTS])
if "def _has_custom_icon(" not in open(os.path.join(mac, "Mac project", "the_forge_app.py"), encoding="utf-8").read():
    raise SystemExit("the Mac project's the_forge_app.py has lost its icon check (forge_668/forge_icon_668.py)")
notes = " ".join(open(os.path.join(HERE, "notes_681.txt"), encoding="utf-8").read().split())
if not notes or "TODO" in notes:
    raise SystemExit("notes_681.txt: say what is new in 681 first")
OPL = json.load(open(os.path.join(op_dir, "op_files.json"), encoding="utf-8"))
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "check_op.py"), op_dir])
CARRY = " The full page carries Ingenium %s, Carpe Diem %s, Inkwell %s and Clavis %s, and beside it The Offline Project %s, whole." % (V["ingenium"], V["cd"], V["inkwell"], V["clavis"], OPL["build"])
NAMES = [pc["name"] for p in lst["parts"] for pc in p["pieces"]]


def new_block():
    return "\n".join(textwrap.wrap("New in 681. " + notes + CARRY, 72)) + "\n\nNew in 680, the build before."


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if s.count(a) == 0 and b in s:
            continue  # written by an earlier run of this script
        if s.count(a) != 1:
            raise SystemExit("%s: %r not found once" % (path, a[:60]))
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)


def build_info(path):
    s = open(path, encoding="utf-8").read()
    s, n1 = re.subn(r"^Pass: 680$", "Pass: 681", s, count=1, flags=re.M)
    s, n2 = re.subn(r"^Stamp: 9t12$", "Stamp: 9t13", s, count=1, flags=re.M)
    s, n3 = re.subn(r"^Build: \d{4}-\d{2}-\d{2}$", "Build: " + DATE, s, count=1, flags=re.M)
    if (n1, n2, n3) != (1, 1, 1) and not ("Pass: 681" in s and n3 == 1):
        raise SystemExit("%s: its Pass, Stamp or Build line was not found once" % path)
    open(path, "w", encoding="utf-8", newline="").write(s)


HEAD = ("Build 680 (9t12), 2027-01-02. Made by The Forge, 2 January 2027.", "Build 681 (9t13), %s. Made by The Forge, %s." % (DATE, LONG))


def readme(path):
    edit(path, [HEAD, ("New in 679, the build before.", "New in 679."), ("New in 680.", new_block())])


def put(src, dst):
    if os.path.lexists(dst):
        os.remove(dst)
    shutil.copyfile(src, dst)   # 679: copied, never linked, so a later run of the pass cannot change a repository's copy by itself


def place(page_dst, parts_dst):
    """the quick page at page_dst, its pieces and parts.json in the folder parts_dst; a part or piece of an earlier build that is no
    longer named is taken away"""
    os.makedirs(parts_dst, exist_ok=True)
    for n in os.listdir(parts_dst):
        if n not in NAMES and re.fullmatch(r"forge-bi-[a-z]+(\.\d+)?\.(txt|js)", n):  # (679: Clavis's part among those named)
            os.remove(os.path.join(parts_dst, n))
    for n in NAMES:
        put(os.path.join(PARTS, n), os.path.join(parts_dst, n))
    shutil.copyfile(os.path.join(PARTS, "parts.json"), os.path.join(parts_dst, "parts.json"))
    shutil.copyfile(QUICK, page_dst)
    subprocess.check_call([sys.executable, "-I", PARTS_PY, "check", page_dst, parts_dst])


CHECK_OP = os.path.join(HERE, "check_op.py")


def place_op(dst, check_dir):
    """The Offline Project's folder at dst (an earlier copy taken away first), each file copied, and check_op.py in check_dir; then checked there"""
    if os.path.lexists(dst):
        shutil.rmtree(dst)
    for f in OPL["files"] + [{"path": "op_files.json"}]:
        a = os.path.join(op_dir, *f["path"].split("/"))
        b = os.path.join(dst, *f["path"].split("/"))
        os.makedirs(os.path.dirname(b), exist_ok=True)
        put(a, b)
    shutil.copyfile(CHECK_OP, os.path.join(check_dir, "check_op.py"))
    subprocess.check_call([sys.executable, "-I", CHECK_OP, dst])


# Windows
place(os.path.join(win, "the_forge.html"), os.path.join(win, "the_forge_parts"))
shutil.copyfile(PARTS_PY, os.path.join(win, "forge_parts.py"))
place_op(os.path.join(win, "the_offline_project"), win)
build_info(os.path.join(win, "BUILD_INFO.txt"))
readme(os.path.join(win, "README.txt"))
# iPhone and iPad: the parts in www itself, beside the quick page
for rel in ("www", os.path.join("iphone-ipad", "TheForge", "www")):
    place(os.path.join(ios, rel, "the_forge.html"), os.path.join(ios, rel))
shutil.copyfile(PARTS_PY, os.path.join(ios, "iphone-ipad", "forge_parts.py"))
place_op(os.path.join(ios, "iphone-ipad", "TheForge", "www", "the_offline_project"), os.path.join(ios, "iphone-ipad"))
build_info(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"))
readme(os.path.join(ios, "iphone-ipad", "README.txt"))
# the Mac
place(os.path.join(mac, "Mac project", "the_forge.html"), os.path.join(mac, "Mac project", "the_forge_parts"))
shutil.copyfile(PARTS_PY, os.path.join(mac, "Mac project", "forge_parts.py"))
place_op(os.path.join(mac, "Mac project", "the_offline_project"), os.path.join(mac, "Mac project"))
build_info(os.path.join(mac, "Mac project", "BUILD_INFO.txt"))
readme(os.path.join(mac, "Mac project", "README.txt"))
# Fire
for rel in ("", os.path.join("app", "src", "main", "assets")):
    place(os.path.join(fire, rel, "the_forge.html"), os.path.join(fire, rel, "the_forge_parts"))
shutil.copyfile(PARTS_PY, os.path.join(fire, "forge_parts.py"))
place_op(os.path.join(fire, "app", "src", "main", "assets", "the_offline_project"), fire)
build_info(os.path.join(fire, "BUILD_INFO.txt"))
edit(os.path.join(fire, "README.txt"), [HEAD])
edit(os.path.join(fire, "app", "build.gradle"), [("versionName '680'", "versionName '681'")])
sys.path.insert(0, os.path.join(SRC, "security"))
import fingerprint
fingerprint.write(os.path.join(win, "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts", "the_offline_project/op_files.json"])
fingerprint.write(os.path.join(mac, "Mac project", "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts", "the_offline_project/op_files.json"])
fingerprint.write(os.path.join(fire, "BUILD_INFO.txt"), ["the_forge.html", "the_forge_parts", "app/src/main/assets/the_forge.html",
                                                          "app/src/main/assets/the_forge_parts", "app/src/main/assets/the_offline_project/op_files.json"])
fingerprint.write(os.path.join(ios, "iphone-ipad", "BUILD_INFO.txt"), ["TheForge/www/the_forge.html", "TheForge/www/parts.json", "TheForge/www/the_offline_project/op_files.json"])  # 679: www now holds a folder (the list fingerprints every file in it)
print("The Forge 681 (%s) written into %s, %s, %s and %s: the quick page and %d pieces each; %s" % (
    DATE, win, ios, mac, fire, len(NAMES), CARRY.strip()))

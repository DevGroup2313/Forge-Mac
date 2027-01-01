"""Pass 678 of the Forge: the apps it carries at their newest builds, and The Forge kept in every repository in parts that GitHub
keeps.

The owner's words (1 January 2027): "I want Ingenium's copy inside of the Forge and all of the other apps' copies to be updated to
their latest versions inside of the Forge. I want all of the apps to also be updated to their latest versions inside of Ingenium as
well, that should be made the standard practice. Please make that a rule for both apps so that they are always properly updated and
always carry the latest apps for all of their editions, not just main editions and also for all of my devices, not just the mac and
windows."

Until 677 the full page held the apps it carries inside itself, and every repository but the Mac's kept that one page (94.9 MB at
677, near the 100 MiB GitHub keeps in one file). The newest builds are larger: Carpe Diem 1123 alone is 80.7 MB as The Forge carries
it, and Ingenium's lean page more. So from 678 every repository keeps the quick page with the apps beside it in parts, as the Mac
project has kept them since 644 (forge_parts.py, beside this script), and each device's build makes its own copy from them.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 678, 9t10;
  2. the fingerprints of the apps it now carries, first among those the page names as the owner's own (forge-trust-shas, as 649);
  3. the loading bar's map of the page's scripts made again (as 643);
  4. the full page: Ingenium, Carpe Diem and Inkwell, each checked as it goes in (632's checks: Ingenium's lean page names its
     version and carries no app of its own; Carpe Diem's names its pass and is not The Forge; Inkwell's names its build), and its own
     new lean page, its places' blocks left for the page to give back (as 677);
  5. the repositories' form (forge_parts.py split): the quick page and its parts, each checked to make the full page again.

usage:
  forge678.py THE_FORGE_677.html INGENIUM_LEAN.html CARPE_DIEM.html INKWELL.html OUT_DIR
THE_FORGE_677.html is the 677 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html, which carries its
apps). INGENIUM_LEAN.html is Ingenium's lean page (lean_ingenium.py beside this script, from Ingenium's page as its apps carry it).
CARPE_DIEM.html and INKWELL.html are those apps' pages as released. It reads nothing but those pages and this folder."""
import base64
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys

STAMP, PASS, DATE = "9t10", "678", "2027-01-01"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t09", "677", "2027-01-01"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 6:
    sys.exit(__doc__)
src, ing_p, cd_p, ink_p, out_dir = sys.argv[1:6]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given or ' data-defer="the_forge_parts/' in given:
    raise SystemExit("give the 677 page as released (the full page: it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 677 page carries, checked against its size and fingerprint (as 677)"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 677 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if want.get("host"):
        t = raw.decode("utf-8")
        for hid in want["host"]:
            h = re.search(r'<script type="application/json" id="%s">([^<]*)</script>' % re.escape(hid), given)
            a2 = '<script type="application/json" id="%s" data-from-host="1"></script>' % hid
            if not h or t.count(a2) != 1:
                raise SystemExit(hid + ": its block was not found once in the page and in its own copy")
            t = t.replace(a2, '<script type="application/json" id="%s">%s</script>' % (hid, h.group(1)), 1)
        raw = t.encode("utf-8")
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 677 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 677 page")


# THE APPS IT CARRIES, each checked here as it goes in (632's checks)
def ingenium(t):
    m = re.search(r'var ING_VERSION="([0-9.]+)",ING_PAGE_DATE="([^"]*)";', t)
    if not m or "var BI={};" not in t or re.search(r'<script\b[^>]*\sid="(ing-tail:)?ing-(builtin-[a-z0-9-]+|demo-cd|demo-forge)"', t) or ' data-side="' in t:
        raise SystemExit("Ingenium: not its lean page (a version, no apps of its own carried, and whole)")
    return {"key": "ingenium", "title": "Ingenium", "version": m.group(1), "build": "", "date": m.group(2), "name": "ingenium.html"}


def carpediem(t):
    m = re.search(r'window\.CD_BUILD=\{date:"([^"]*)",pass:"(\d+)",stamp:"([^"]*)"', t)
    if not m or 'id="section-forge"' in t or not re.search(r"<title>[^<]*Carpe Diem", t[:400000]):
        raise SystemExit("Carpe Diem: not its page")
    return {"key": "cd", "title": "Carpe Diem", "version": m.group(2), "build": m.group(3), "date": m.group(1), "name": "carpe_diem.html"}


def inkwell(t):
    m = re.search(r"<!-- BUILD='([\d.]+)'", t[:2000])
    if not m or "Inkwell" not in t[:4000]:
        raise SystemExit("Inkwell: not its page")
    return {"key": "inkwell", "title": "Inkwell", "version": m.group(1), "build": "", "date": DATE, "name": "Inkwell.html"}


ing_t = open(ing_p, encoding="utf-8").read()
cd_t = open(cd_p, encoding="utf-8").read()
ink_t = open(ink_p, encoding="utf-8").read()
APPS = [(ingenium(ing_t), ing_t, "forge-bi-ingenium"), (carpediem(cd_t), cd_t, "forge-bi-cd"), (inkwell(ink_t), ink_t, "forge-bi-inkwell")]
for mt, t, _ in APPS:
    if re.search(r"<script[^>]+src=[\"']https?://[^\"']*claude\.ai", t[:20000]):
        raise SystemExit(mt["title"] + ": carries a script from outside that does not belong")
    old = [a for a in META["apps"] if a["key"] == mt["key"]][0]
    print("  %s: %s, carried until now %s" % (mt["title"], mt["version"], old["version"]))


def rep(a, b, count=1):
    global s
    n = s.count(a)
    if n != count:
        raise SystemExit("expected %d, found %d: %r" % (count, n, a[:120]))
    s = s.replace(a, b)


# 1. THE BUILD STAMP
rep('window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (PREV_DATE, PREV_PASS, PREV_STAMP),
    'window.CD_BUILD={date:"%s",pass:"%s",stamp:"%s"};' % (DATE, PASS, STAMP))
rep('<span class="build">Build %s · %s</span>' % (PREV_PASS, PREV_STAMP), '<span class="build">Build %s · %s</span>' % (PASS, STAMP), 2)

# 1b. THE APPS IT RECOGNISES: The Forge knows a page of its own by its section element (<section id="section-forge">), not by that
# text anywhere in a page. Ingenium 9.18's own code names it in quotes (a check of Carpe Diem's demonstrations), so the library took
# the copy of Ingenium for a Forge and refused it (tests/t_678_carry.js, 1 January 2027). Carpe Diem is told from The Forge by the
# same element. The mark is still written in two halves, so that no page holds it whole by accident.
rep("var FORGE_MARK='id=\"section-'+'forge\"';\n",
    "var FORGE_MARK='id=\"section-'+'forge\"';\n"
    "var FORGE_MARKED=function(h){ return new RegExp('<section\\\\b[^>]*\\\\s'+FORGE_MARK).test(h); };\n")
rep("detect:function(h,head,title){ return /^\\s*Carpe Diem\\b/i.test(title) && h.indexOf(FORGE_MARK)<0; }",
    "detect:function(h,head,title){ return /^\\s*Carpe Diem\\b/i.test(title) && !FORGE_MARKED(h); }")
rep("detect:function(h,head,title){ return /^\\s*The Forge\\b/i.test(title) || h.indexOf(FORGE_MARK)>=0; }",
    "detect:function(h,head,title){ return /^\\s*The Forge\\b/i.test(title) || FORGE_MARKED(h); }")

# 2. THE OWNER'S APPS: the fingerprints of those it now carries first, then those it named before (as 649)
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
shas = [hashlib.sha256(t.encode("utf-8")).hexdigest() for _, t, _ in APPS]
old_shas = json.loads(m.group(1))
shas += [h for h in old_shas if h not in shas]
s = s[:m.start(1)] + json.dumps(shas, separators=(",", ":")) + s[m.end(1):]
print("  the owner's apps it names: %d fingerprints (%d before)" % (len(shas), len(old_shas)))

CITIES = ["alexandria", "thebes", "babylon", "tenochtitlan", "minoan", "angkor", "citadelle", "vale", "isle", "city"]


def boot_map(t):
    """The loading page's bar: where each of the page's scripts begins, in thousandths of the page (as pass 643)."""
    mark = "/*FORGE_BOOT_MAP*/"
    i = t.find(mark)
    if i < 0:
        return t
    j = t.index("]", i) + 1
    t = t[:i] + mark + "[]" + t[j:]
    marks, pos, low = [], 0, t.lower()
    while True:
        a = low.find("<script", pos)
        if a < 0:
            break
        marks.append(a)
        z = low.find("</script", a + 7)
        if z < 0:
            break
        pos = z + 8
    mm = [min(999, int(x * 1000 / len(t))) for x in marks]
    return t.replace(mark + "[]", mark + json.dumps(mm, separators=(",", ":")), 1)


# 3. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())


# 4. THE FULL PAGE: the apps it carries
blocks_out, metas = [], []


def carry(meta, raw, block_id, self_copy=False, stored=None, host=None):
    b = raw.encode("utf-8")
    z = bytearray(gzip.compress((stored if stored is not None else raw).encode("utf-8"), 9, mtime=0))
    meta = dict(meta, id=block_id, size=len(b), sha256=hashlib.sha256(b).hexdigest(), gz=len(z))
    if self_copy:
        meta["self"] = True
    if host:
        meta["host"] = host
    metas.append(meta)
    blocks_out.append('<script type="forge/b64" id="%s">%s</script>' % (block_id, base64.b64encode(bytes(z)).decode("ascii")))


for mt, t, ident in APPS:
    carry(mt, t, ident)
# the own copy without its places' blocks, which the library puts back from the page (as 677); each is put back exactly, or the copy
# would not be its own fingerprint, and this pass checks that before writing anything
HOST = re.findall(r'<script type="application/json" id="(forge-quiet-place-[a-z]+)">', lean)
if sorted(HOST) != sorted("forge-quiet-place-" + x for x in CITIES + ["lake"]):
    raise SystemExit("the places' blocks of the lean page are %s" % HOST)
bare = lean
for hid in HOST:
    bare, n = re.subn(r'<script type="application/json" id="%s">[^<]*</script>' % re.escape(hid), '<script type="application/json" id="%s" data-from-host="1"></script>' % hid, bare)
    if n != 1:
        raise SystemExit(hid + ": not found once in the lean page")
back = bare
for hid in HOST:
    txt = re.search(r'<script type="application/json" id="%s">([^<]*)</script>' % re.escape(hid), lean).group(1)
    back = back.replace('<script type="application/json" id="%s" data-from-host="1"></script>' % hid, '<script type="application/json" id="%s">%s</script>' % (hid, txt), 1)
if back != lean:
    raise SystemExit("the own copy would not be made whole again exactly")
carry({"key": "forge", "title": "The Forge", "version": PASS, "build": STAMP, "date": DATE, "name": "the_forge.html"}, lean, "forge-bi-self", True, stored=bare, host=HOST)
sig = hashlib.sha256((STAMP + "|" + "|".join(x["sha256"] for x in metas)).encode()).hexdigest()[:24]
meta_block = '<script type="application/json" id="forge-bi-meta">%s</script>' % json.dumps(
    {"format": "forge-builtin", "stamp": STAMP, "sig": sig, "apps": metas}, separators=(",", ":")).replace("</", "<\\/")
k = lean.rfind("</body>")
full = boot_map(lean[:k] + "\n<!-- PASS " + PASS + " · the apps the Forge carries (lean copies), and its own page -->\n" + meta_block + "\n" + "\n".join(blocks_out) + "\n" + lean[k:])
open(os.path.join(out_dir, "the_forge.html"), "w", encoding="utf-8").write(full)
print("full", len(full.encode("utf-8")), hashlib.sha256(full.encode("utf-8")).hexdigest())
for x in metas:
    print("  carries", x["title"], x["version"], x["size"], "bytes,", x["gz"], "compressed")

# 5. THE REPOSITORIES' FORM: the quick page and its parts, each no larger than GitHub keeps, checked to make the full page again
repo = os.path.join(out_dir, "repository")
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "split", os.path.join(out_dir, "the_forge.html"), repo])
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "check", os.path.join(repo, "the_forge.html"), os.path.join(repo, "the_forge_parts")])

"""Pass 680 of the Forge: Ingenium as it was released, in place of the copy made before its release.

The owner's words (1 January 2027): "I want Ingenium's copy inside of the Forge and all of the other apps' copies to be updated to
their latest versions inside of the Forge. ... Please make that a rule for both apps so that they are always properly updated and always
carry the latest apps for all of their editions, not just main editions and also for all of my devices, not just the mac and windows."
And (2 January 2027): "Please commit and push any held builds".

678 and 679 carry a copy of Ingenium 9.18 made before 9.18 was released. Ingenium's release found one fault in it: once Vesta's
hourglass had been drawn (the Focus page), no other page of Ingenium would open. Ingenium 9.18 as released has the fix, and Fabrica's
loom, hand press and tower of floors beside the tree of versions. This pass carries that page, made lean by lean_ingenium.py beside
this script (678's recipe). Everything 679 brought stays as it is: Clavis, The Offline Project whole, the switch's raised rows and tick.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 680, 9t12;
  2. Ingenium's fingerprint first among the owner's apps (forge-trust-shas), then those named before;
  3. the loading bar's map (as 643), the full page (Carpe Diem, Inkwell and Clavis as 679 carries them, each checked by its length and
     fingerprint; Ingenium; its own new lean page) and the repositories' form (forge_parts.py split), each checked to make the full
     page again.

usage:
  forge680.py THE_FORGE_679_FULL.html INGENIUM_LEAN.html OUT_DIR
THE_FORGE_679_FULL.html is the 679 page made whole from its parts (forge_parts.py join, byte for byte). INGENIUM_LEAN.html is
lean_ingenium.py's page from Ingenium's page as its apps carry it. It reads nothing but those two pages and this folder."""
import base64
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys

STAMP, PASS, DATE = "9t12", "680", "2027-01-02"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t11", "679", "2027-01-02"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, ing_p, out_dir = sys.argv[1:4]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given or ' data-defer="the_forge_parts/' in given:
    raise SystemExit("give the 679 page made whole (forge_parts.py join): it carries its apps")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 679 page carries, checked against its size and fingerprint (as 679)"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 679 page does not carry " + ident)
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
        raise SystemExit(ident + ": not the copy the 679 page names")
    return raw.decode("utf-8"), want, m.group(0)


s, _, _ = carried("forge-bi-self")
if 'pass:"%s"' % PREV_PASS not in s or 'id="forge-679-op"' not in s or "forge-bi-clavis" not in given:
    raise SystemExit("this is not the 679 page")
KEEP = {}
for ident in ("forge-bi-cd", "forge-bi-inkwell", "forge-bi-clavis"):
    _, want, block = carried(ident)
    KEEP[ident] = (want, block)
    print("  keeps %s %s as 679 carries it (%d bytes)" % (want["title"], want["version"], want["size"]))

# INGENIUM, checked here as it goes in (632's checks)
ing_t = open(ing_p, encoding="utf-8").read()
m = re.search(r'var ING_VERSION="([0-9.]+)",ING_PAGE_DATE="([^"]*)";', ing_t)
if (not m or "var BI={};" not in ing_t or ' data-side="' in ing_t
        or re.search(r'<script\b[^>]*\sid="(ing-tail:)?ing-(builtin-[a-z0-9-]+|demo-cd|demo-forge)"', ing_t)):
    raise SystemExit("Ingenium: not its lean page (a version, no apps of its own carried, and whole)")
if re.search(r"<script[^>]+src=[\"']https?://[^\"']*claude\.ai", ing_t[:20000]):
    raise SystemExit("Ingenium: carries a script from outside that does not belong")
ING = {"key": "ingenium", "title": "Ingenium", "version": m.group(1), "build": "", "date": m.group(2), "name": "ingenium.html"}
old = [a for a in META["apps"] if a["key"] == "ingenium"][0]
ing_sha = hashlib.sha256(ing_t.encode("utf-8")).hexdigest()
if ing_sha == old["sha256"]:
    raise SystemExit("Ingenium: 679 already carries this copy")
print("  Ingenium: %s (%s), carried until now %s (%s)" % (ING["version"], ing_sha[:16], old["version"], old["sha256"][:16]))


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

# 2. THE OWNER'S APPS: Ingenium's fingerprint first, then those named before (as 649)
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
old_shas = json.loads(m.group(1))
shas = [ing_sha] + [h for h in old_shas if h != ing_sha]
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


# 3. THE FULL PAGE AND THE REPOSITORIES' FORM
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())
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


carry(ING, ing_t, "forge-bi-ingenium")
for ident in ("forge-bi-cd", "forge-bi-inkwell", "forge-bi-clavis"):
    metas.append(KEEP[ident][0])
    blocks_out.append(KEEP[ident][1])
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
if sorted(a["id"] for a in metas) != sorted(a["id"] for a in META["apps"]):
    raise SystemExit("the page would not carry the same apps as 679: %s" % [a["id"] for a in metas])
sig = hashlib.sha256((STAMP + "|" + "|".join(x["sha256"] for x in metas)).encode()).hexdigest()[:24]
meta_block = '<script type="application/json" id="forge-bi-meta">%s</script>' % json.dumps(
    {"format": "forge-builtin", "stamp": STAMP, "sig": sig, "apps": metas}, separators=(",", ":")).replace("</", "<\\/")
k = lean.rfind("</body>")
full = boot_map(lean[:k] + "\n<!-- PASS " + PASS + " · the apps the Forge carries (lean copies), and its own page -->\n" + meta_block + "\n" + "\n".join(blocks_out) + "\n" + lean[k:])
open(os.path.join(out_dir, "the_forge.html"), "w", encoding="utf-8").write(full)
print("full", len(full.encode("utf-8")), hashlib.sha256(full.encode("utf-8")).hexdigest())
for x in metas:
    print("  carries", x["title"], x["version"], x["size"], "bytes,", x["gz"], "compressed")
repo = os.path.join(out_dir, "repository")
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "split", os.path.join(out_dir, "the_forge.html"), repo])
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "check", os.path.join(repo, "the_forge.html"), os.path.join(repo, "the_forge_parts")])

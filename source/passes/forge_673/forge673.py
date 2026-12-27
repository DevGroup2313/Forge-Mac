"""Pass 673 of the Forge: The page, a new room of The Forge's own Author Studio, to change any part of The Forge where it stands.

Built on the owner's word, "Build all three" (27 December 2026), after her previews by Day and by Night. Her words (27 December
2026): "I want to be able to edit and update all of my apps in the same way as its done on the Offline Project's Author Studio", and
"I want each app to have their own independant Author Studio that just works and behaves in the same manner". The Forge's own copy
(page_fg.js, page_fg.css, beside this script), as Carpe Diem 1117 and Ingenium 8.93 have theirs, written for The Forge.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 673, 9t05;
  2. The page joined into the Studio (script cd-author-studio): the room in Start here after The Guide; page: [] in the Studio's
     store (blank()), so its log, its Undo and its saved versions hold the page's changes; pgxLay() in applyAll(), so an Undo, a saved
     version brought back or an import lays the page again; the room's painter (P.page); goRoom ends the room's work; the screen (a
     copy of the page) and its row are not shown in this room, since the page itself is in view; the room's code inside the Studio,
     before window.cdAuthor, and its look before the Studio's script;
  3. the loading bar's map of the page's scripts made again (as pass 643);
  4. the full page: the apps it carries, as 672 carried them (each checked against the size and fingerprint the 672 page names), and
     its own new lean page, its places' blocks left for the page to give back (as 671 and 672).
The Forge's Studio has no French layer; the room speaks English, as the rest of The Forge's Studio does.

usage:
  forge673.py THE_FORGE_672.html OUT_DIR
THE_FORGE_672.html is the 672 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html). It reads nothing but
that page and this folder."""
import base64, gzip, hashlib, io, json, os, re, sys

STAMP, PASS, DATE = "9t05", "673", "2026-12-27"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t04", "672", "2026-12-27"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 672 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 672 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 672 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if want.get("host"):
        # 671 and 672 left their own copy's places' blocks empty, to be given back from the page itself (biHost): they are put back here, the same way
        t = raw.decode("utf-8")
        for hid in want["host"]:
            h = re.search(r'<script type="application/json" id="%s">([^<]*)</script>' % re.escape(hid), given)
            a2 = '<script type="application/json" id="%s" data-from-host="1"></script>' % hid
            if not h or t.count(a2) != 1:
                raise SystemExit(hid + ": its block was not found once in the page and in its own copy")
            t = t.replace(a2, '<script type="application/json" id="%s">%s</script>' % (hid, h.group(1)), 1)
        raw = t.encode("utf-8")
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 672 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 672 page")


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
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
named = json.loads(m.group(1))
for t in (ing_t, cd_t, ink_t):
    if hashlib.sha256(t.encode("utf-8")).hexdigest() not in named:
        raise SystemExit("an app the 672 page carries is not among the owner's apps it names")


# 2. THE PAGE, joined into The Forge's own Studio
if "pgxLay" in s or 'id="cd-page-css"' in s:
    raise SystemExit("The page is already in this page")
JS = open(os.path.join(HERE, "page_fg.js"), encoding="utf-8").read()
CSS = open(os.path.join(HERE, "page_fg.css"), encoding="utf-8").read()
GUIDE = r"""      ['guide', '\u2753', 'The Guide', 'How the Studio works, in five short parts. Read this first if anything here is unclear.'],"""
ROOM = r"""      ['page', '\ud83d\udcc4', 'The page', 'Point at any part of The Forge, press it, and change it where it stands: rewrite, copy, cut, paste, delete, move, add after it or change its look.'],"""
rep(GUIDE, GUIDE + "\n" + ROOM)
rep("      layout: { order: {}, pos: {}, size: {} },", "      layout: { order: {}, pos: {}, size: {} },\n      page: [],")
rep("    try { applyLicence(); } catch (e) {}", "    try { applyLicence(); } catch (e) {}\n    try { pgxLay(); } catch (e) {}")
rep("var P = {\n    interface: function () {", "var P = {\n    page: function () { pgxPaint(); },\n    interface: function () {")
rep("  function goRoom(id) {\n    cur = id;", "  function goRoom(id) {\n    if (id !== 'page') { try { pgxOff(); } catch (e) {} }\n    cur = id;")
rep("var open = root && root.classList.contains('open') && screenOn();", "var open = root && root.classList.contains('open') && screenOn() && cur !== 'page';")
rep("if (!body || document.getElementById('cd-au-screen-btn')) return;", "if (!body || cur === 'page' || document.getElementById('cd-au-screen-btn')) return;")
rep("  window.cdAuthor = { open: function () {", JS + "\n  window.cdAuthor = { open: function () {")
rep('<script id="cd-author-studio">', '<style id="cd-page-css">\n' + CSS + '</style>\n<script id="cd-author-studio">')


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


keep = lambda mt: {k: mt[k] for k in ("key", "title", "version", "build", "date", "name")}
carry(keep(ing_m), ing_t, "forge-bi-ingenium")
carry(keep(cd_m), cd_t, "forge-bi-cd")
carry(keep(ink_m), ink_t, "forge-bi-inkwell")
# the own copy without its places' blocks, which the library puts back from the page (3. above); each is put back exactly, or the copy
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


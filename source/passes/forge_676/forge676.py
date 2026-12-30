"""Pass 676 of the Forge: the five rooms brought up to standard, in the Forge's own rooms and in the Carpe Diem it carries.

The owner's words (30 December 2026): "There is white chunk or light grey almost white section area that flashes at the bottom of
Tabula's page when I am typing on the paper inside of the page, it is present in all of the apps that contain Tabula ... Please fix that
issue in Carpe Diem, the Forge, Ingenium, Inkwell, Clavis ... I want it to be fully troubleshooted and upgraded to be brought up to
standards, I want the same done for Abacus, Imago, Scriba and Fontes."

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 676, 9t08;
  2. the rooms (rooms_std.py and tabfix.py, The Forge's own copies of Carpe Diem 1122's fixes): in the Forge's own rooms (cd-src-*),
     by Night Tabula's status bar, Imago's ribbon, tabs, boxes, dividers and hint line, Abacus's formula examples and sheet tab, Scriba's
     language box and Fontes's bibliography bar; by Day Tabula's prompt, Imago's labels and the Fold rows key; a room in its own window
     keeps Night. In the Carpe Diem it carries (1058), the same in its rooms, and Tabula's pale band at the foot of the page while typing
     (its real pages script) is gone: its height is held at once. Its fingerprint joins the owner's apps the page names;
  3. the loading bar's map of the page's scripts made again (as pass 643);
  4. the full page: the apps it carries, as 675 carried them (each checked against the size and fingerprint the 675 page names), the
     Carpe Diem among them with its rooms fixed, and its own new lean page, its places' blocks left for the page to give back.

usage:
  forge676.py THE_FORGE_675.html OUT_DIR
THE_FORGE_675.html is the 675 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html). It reads nothing but
that page and this folder."""
import base64, gzip, hashlib, io, json, os, re, subprocess, sys, tempfile

STAMP, PASS, DATE = "9t08", "676", "2026-12-30"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t07", "675", "2026-12-29"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 675 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 674 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 675 page does not carry " + ident)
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
        raise SystemExit(ident + ": not the copy the 675 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 675 page")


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
        raise SystemExit("an app the 675 page carries is not among the owner's apps it names")


# 2. THE ROOMS (The Forge's own copies of Carpe Diem 1122's fixes, beside this script)
sys.path.insert(0, HERE)
import rooms_std
if "--cd-real-min" in s or 'id="cd-rooms-std-1122"' in s:
    raise SystemExit("676's rooms are already in this page")
FORGE_ONLY = {  # faults of the Forge's older Scriba and Fontes (Carpe Diem 1122's own passed): a Night colour for each
    "scriba": "html.cd-dark #langSel,html.cd-sdark #langSel{background:#2a2f36 !important;color:#f2f5f8 !important;border-color:#3a424d !important;}",
    "fontes": "html.cd-dark #bibBar,html.cd-sdark #bibBar{border-top-color:#343a41 !important;}",
}


def fix_room(name, html):
    if name in rooms_std.PATCH:
        html, notes = rooms_std.PATCH[name](html)
    else:
        html, ok = rooms_std._add_style(html, FORGE_ONLY[name])
        notes = ["Night colours"] if ok else []
    return html, notes


for _sid, _name in (("cd-src-tabula", "tabula"), ("cd-src-abacus", "abacus"), ("cd-src-slides", "imago"), ("cd-src-scriba", "scriba"), ("cd-src-fontes", "fontes")):
    _ms = list(re.finditer(r'(<script type="text/plain" id="%s">)([A-Za-z0-9+/=\s]+)(</script>)' % _sid, s))
    if len(_ms) != 1:
        raise SystemExit("%s: found %d times" % (_sid, len(_ms)))
    _room = base64.b64decode(re.sub(r"\s+", "", _ms[0].group(2))).decode("utf-8")
    _new, _notes = fix_room(_name, _room)
    if not _notes:
        raise SystemExit("%s: nothing applied" % _sid)
    s = s[:_ms[0].start(2)] + base64.b64encode(_new.encode("utf-8")).decode("ascii") + s[_ms[0].end(2):]
    print("  own %s: %s" % (_name, "; ".join(_notes)))
_old_cd_sha = hashlib.sha256(cd_t.encode("utf-8")).hexdigest()
for _var, _name in (("TABULA_SRC", "tabula"), ("ABACUS_SRC", "abacus"), ("SLIDES_SRC", "imago")):
    _ms = list(re.finditer(r'var %s = "([A-Za-z0-9+/=]+)"' % _var, cd_t))
    if len(_ms) != 1:
        raise SystemExit("carried Carpe Diem: %s found %d times" % (_var, len(_ms)))
    _room = base64.b64decode(_ms[0].group(1)).decode("utf-8")
    _new, _notes = rooms_std.PATCH[_name](_room)
    cd_t = cd_t[:_ms[0].start(1)] + base64.b64encode(_new.encode("utf-8")).decode("ascii") + cd_t[_ms[0].end(1):]
    print("  carried Carpe Diem %s: %s" % (_name, "; ".join(_notes)))
if "--cd-real-min" not in base64.b64decode(re.search(r'var TABULA_SRC = "([A-Za-z0-9+/=]+)"', cd_t).group(1)).decode("utf-8"):
    raise SystemExit("the carried Carpe Diem's Tabula is not held at once")
# the owner's apps the page names: the carried Carpe Diem's new fingerprint joins them (its old one stays, for copies already kept)
_m = re.search(r'(<script type="application/json" id="forge-trust-shas">)(.*?)(</script>)', s)
_named = json.loads(_m.group(2))
_new_sha = hashlib.sha256(cd_t.encode("utf-8")).hexdigest()
if isinstance(_named, list):
    _named.append(_new_sha)
elif isinstance(_named, dict):
    _named[_new_sha] = _named[_old_cd_sha]
else:
    raise SystemExit("forge-trust-shas: not a list or a map")
s = s[:_m.start(2)] + json.dumps(_named, separators=(",", ":")) + s[_m.end(2):]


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


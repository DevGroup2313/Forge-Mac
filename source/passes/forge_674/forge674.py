"""Pass 674 of the Forge: its introduction door in The Forge's own colours, type and top bar, with its own 3D anvil restored.

The owner's words of the doors (28 December 2026): "The new introduction doors for Carpe Diem and The Forge while they do look nice do
not match the actual or feature its proper logo and designs. It is an entirely different colour palette and the top bar from the
introduction door looks horrible and out of place", and of The Forge's: "please restore the previous one for its introduction door
since that was basically the logo design". Shown pictures 38 and 39, she chose to build it with Carpe Diem's ("Shelf with rays").

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 674, 9t06;
  2. the door's look (door674.css beside this script, after the door's own style): The Forge's own ground, cards, keys and lift by Day
     and by Night; Georgia for the name and the app's system type for the words; Display, Guide, About and the flag in The Forge's own
     top bar (beside the door's columns on a wide screen, in their own row on a narrow one); the corner marks in The Forge's steel blue.
     The 3D anvil, its gold sunburst, glowing bar and hammer, its dial (now in The Forge's own blue by Night as by Day), its press, flare
     and sparks are the door's own and stay as they were. Chrome 83: the door's places hold where inset and aspect-ratio are unknown;
  3. the loading bar's map of the page's scripts made again (as pass 643);
  4. the full page: the apps it carries, as 673 carried them (each checked against the size and fingerprint the 673 page names), and
     its own new lean page, its places' blocks left for the page to give back (as 671 to 673).

usage:
  forge674.py THE_FORGE_673.html OUT_DIR
THE_FORGE_673.html is the 673 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html). It reads nothing but
that page and this folder."""
import base64, gzip, hashlib, io, json, os, re, sys

STAMP, PASS, DATE = "9t06", "674", "2026-12-28"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t05", "673", "2026-12-27"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 673 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 673 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 673 page does not carry " + ident)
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
        raise SystemExit(ident + ": not the copy the 673 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 673 page")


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
        raise SystemExit("an app the 673 page carries is not among the owner's apps it names")


# 2. THE DOOR'S LOOK, its 3D anvil kept as it was
if 'id="fg-door-674-css"' in s:
    raise SystemExit("674's door is already in this page")
if s.count('<style id="cd-door-full-css">') != 1:
    raise SystemExit("the door's own style was not found once")
CSS = open(os.path.join(HERE, "door674.css"), encoding="utf-8").read()
_i = s.find('<style id="cd-door-full-css">'); _j = s.index("</style>", _i) + len("</style>")
s = s[:_j] + '\n<style id="fg-door-674-css">\n' + CSS + '</style>' + s[_j:]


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


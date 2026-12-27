"""Pass 672 of the Forge: what The Forge keeps, and the signals between its own windows, under names of its own.

The owner's rule (27 December 2026): "I want my apps to not have any dependencies on any other apps, not even the ones that I make.
Everything should always be optional and the apps be self sustained." And, approved the same day: give The Forge its own storage and
channel names, in a new release that keeps the work already saved. The Forge was first made from Carpe Diem, and it still kept its work
under Carpe Diem's names: its whole state as carpe_diem_offline_v1, and about thirty settings named cd_..., cdx_... or carpe_diem_...
(its studio, dock, timer, voice, signatures, review notes); its windows spoke on Carpe Diem's theme channel. Inside each installed
app every app keeps its own storage, but wherever the two are opened from one address (a browser, a site, an app that carries both),
each could read and change the other's.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 672, 9t04;
  2. a small layer, the page's very first script (forge-own-names), that stands in front of the storage The Forge finds (the
     device's own, or the corner a site or an app carrying The Forge gives it): The Forge's code keeps using the names it always used,
     and what it keeps is stored under The Forge's own: carpe_diem_offline_v1 as the_forge_v1, and every cd_, cd-, cdx_ and
     carpe_diem_ name as "the_forge." followed by it. On its first start it copies what is saved under the old names to the new ones,
     once, and deletes nothing, so the work already saved is all there, and an app that shares the address keeps its own. A change
     made in another window of The Forge reaches this one under the names its code knows. Its built-in apps (Tabula, Abacus, Slides,
     Scriba, Fontes), which open in frames of their own at the same address, are given the same layer, so they read what The Forge keeps
     (the hands it signs with, Day or Night) under the same names. The two places that put the hands into a frame's storage write
     them, for a plain frame at the same address, under The Forge's own name too. The previews' keys (cdp:...), The Forge's
     own forge: keys and the hand-over to Tabula are left as they are;
  3. the theme channel between The Forge's windows: the-forge-theme (it was carpe-diem-theme);
  4. the library's entry for The Forge's own copy: its preview reads Night from the_forge_v1;
  5. the loading bar's map of the page's scripts made again (as pass 643);
  6. the full page: the apps it carries, as 671 carried them (each checked against the size and fingerprint the 671 page names), and
     its own new lean page, its places' blocks left for the page to give back (as 671).

usage:
  forge672.py THE_FORGE_671.html OUT_DIR
THE_FORGE_671.html is the 671 page as released (Forge-windows, branch claude/tender-fermat-3f415n, the_forge.html). It reads nothing but
that page and this folder."""
import base64, gzip, hashlib, io, json, os, re, sys

STAMP, PASS, DATE = "9t04", "672", "2026-12-27"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t03", "671", "2026-12-26"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 3:
    sys.exit(__doc__)
src, out_dir = sys.argv[1:3]
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given:
    raise SystemExit("give the 671 page as released (it carries its apps)")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 671 page carries, checked against its size and fingerprint"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 671 page does not carry " + ident)
    raw = gzip.decompress(base64.b64decode(m.group(1)))
    want = [a for a in META["apps"] if a["id"] == ident][0]
    if want.get("host"):
        # 671 left its own copy's places' blocks empty, to be given back from the page itself (biHost): they are put back here, the same way
        t = raw.decode("utf-8")
        for hid in want["host"]:
            h = re.search(r'<script type="application/json" id="%s">([^<]*)</script>' % re.escape(hid), given)
            a2 = '<script type="application/json" id="%s" data-from-host="1"></script>' % hid
            if not h or t.count(a2) != 1:
                raise SystemExit(hid + ": its block was not found once in the page and in its own copy")
            t = t.replace(a2, '<script type="application/json" id="%s">%s</script>' % (hid, h.group(1)), 1)
        raw = t.encode("utf-8")
    if len(raw) != want["size"] or hashlib.sha256(raw).hexdigest() != want["sha256"]:
        raise SystemExit(ident + ": not the copy the 671 page names")
    return raw.decode("utf-8"), want


s, _ = carried("forge-bi-self")
ing_t, ing_m = carried("forge-bi-ingenium")
cd_t, cd_m = carried("forge-bi-cd")
ink_t, ink_m = carried("forge-bi-inkwell")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 671 page")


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
        raise SystemExit("an app the 671 page carries is not among the owner's apps it names")


# 2. THE LAYER: the page's very first script
LAYER = '<script id="forge-own-names">/* THE FORGE 672 (27 December 2026): what The Forge keeps is kept under names of its own (the owner\'s rule that each app\n   stands on its own). Its code still asks for the names it always used; this layer stores them as The Forge\'s: carpe_diem_offline_v1 as\n   the_forge_v1, and every cd_, cd-, cdx_ and carpe_diem_ name as "the_forge." followed by it. On the first start of 672 what was saved\n   under the old names is copied across once; nothing is deleted. */\n(function forgeOwnNames(){\n  var W = window, L;\n  try { L = W.localStorage; } catch (e) { return; }\n  if (!L || W.__forgeOwnNames) return;\n  W.__forgeOwnNames = 1;\n  /* The Forge\'s built-in apps (Tabula, Abacus, Slides, Scriba, Fontes) open in frames of their own at the same address and share what it\n     keeps (the hands it signs with, Day or Night): each is given this same layer, first in its head, so both read the same names */\n  W.__forgeOwnNamesIn = function (h) { try { if (typeof h !== "string" || h.indexOf(\'id="forge-own-names"\') >= 0) return h; var i = h.indexOf("<head>"); if (i < 0) return h;\n    return h.slice(0, i + 6) + \'<script id="forge-own-names">(\' + forgeOwnNames.toString() + \')();<\\/script>\' + h.slice(i + 6); } catch (e) { return h; } };\n  var OLD = "carpe_diem_offline_v1", NEW = "the_forge_v1", PRE = "the_forge.", FAM = /^(cd[_-]|cdx_|carpe_diem_)/, H = Object.prototype.hasOwnProperty;\n  function own(k) { k = String(k); if (k === OLD) return NEW; if (FAM.test(k)) return PRE + k; return k; }\n  function back(k) { if (k === NEW) return OLD; if (typeof k === "string" && k.indexOf(PRE) === 0 && FAM.test(k.slice(PRE.length))) return k.slice(PRE.length); return k; }\n  function real() { var a = [], i, n = 0; try { n = L.length; for (i = 0; i < n; i++) a.push(L.key(i)); } catch (e) {} return a; }\n  function view() { var a = []; real().forEach(function (k) { if (k != null && own(k) === k) a.push(back(k)); }); return a; }\n  try {\n    if (L.getItem("the_forge.moved") === null) {\n      real().forEach(function (k) { if (k == null) return; var o = own(k); if (o !== k && L.getItem(o) === null) { var v = L.getItem(k); if (v !== null) L.setItem(o, v); } });\n      L.setItem("the_forge.moved", "672");\n    }\n  } catch (e) {}\n  var api = {\n    getItem: function (k) { return L.getItem(own(k)); },\n    setItem: function (k, v) { L.setItem(own(k), String(v)); },\n    removeItem: function (k) { L.removeItem(own(k)); },\n    key: function (i) { var a = view(); i = Number(i); return (i >= 0 && i < a.length) ? a[i] : null; },\n    clear: function () { view().forEach(function (k) { L.removeItem(own(k)); }); }\n  };\n  try {\n    var V = new Proxy(api, {\n      get: function (t, p) { if (p === "length") return view().length; if (typeof p !== "string") return undefined; if (H.call(api, p)) return api[p]; var v = L.getItem(own(p)); return v === null ? undefined : v; },\n      set: function (t, p, v) { if (typeof p === "string" && p !== "length" && !H.call(api, p)) L.setItem(own(p), String(v)); return true; },\n      deleteProperty: function (t, p) { if (typeof p === "string" && !H.call(api, p)) L.removeItem(own(p)); return true; },\n      has: function (t, p) { return typeof p === "string" && (H.call(api, p) || p === "length" || L.getItem(own(p)) !== null); },\n      ownKeys: function () { return view(); },\n      getOwnPropertyDescriptor: function (t, p) { if (typeof p === "string" && !H.call(api, p)) { var v = L.getItem(own(p)); if (v !== null) return { value: v, writable: true, enumerable: true, configurable: true }; } return undefined; }\n    });\n    Object.defineProperty(W, "localStorage", { get: function () { return V; }, configurable: true });\n  } catch (e) { return; }\n  try {\n    var kd = Object.getOwnPropertyDescriptor(StorageEvent.prototype, "key");\n    if (kd && kd.get) Object.defineProperty(StorageEvent.prototype, "key", { configurable: true, enumerable: true, get: function () { var v = kd.get.call(this); return v == null ? v : back(v); } });\n  } catch (e) {}\n})();\n</script>'
if 'id="forge-own-names"' in s:
    raise SystemExit("the page already has the layer")
i = s.find("<head>")
if i < 0 or s.find("<script") < i:   # the first <head> is the page's own (its code names <head> again in strings)
    raise SystemExit("the page's head is not where it was expected")
s = s[:i + 6] + "\n" + LAYER + s[i + 6:]
if s.find("<script") != s.find('<script id="forge-own-names">'):
    raise SystemExit("the layer is not the first script")

# 2b. THE BUILT-IN APPS' PAGES are given the same layer (the two places that prepare them: one window, and each further one)
rep('var __h=__cdDecSrc(which);', 'var __h=(window.__forgeOwnNamesIn?window.__forgeOwnNamesIn(__cdDecSrc(which)):__cdDecSrc(which));', 2)

# 2c. THE TWO PLACES THAT PUT THE HANDS INTO A FRAME'S STORAGE: a frame at the same address that has no layer yet (an empty frame, before
#     its app opens) shares The Forge's storage, so the hands go in under The Forge's own name, through its own layer; a frame that keeps
#     its own corner (a preview of a carried app) keeps receiving them there, as before
OWN_LS = "(function(w){ try { var l = w.localStorage; if (w !== window && !w.__forgeOwnNames && window.__forgeOwnNames && w.Storage && l instanceof w.Storage) return window.localStorage; return l; } catch (e) { return w.localStorage; } })"
rep("w.localStorage.setItem(KEY, JSON.stringify(list.slice(0, 24)));", OWN_LS + "(w).setItem(KEY, JSON.stringify(list.slice(0, 24)));")
rep('      if (!win || !win.localStorage) return;\n      var list = [];\n      try { list = JSON.parse(win.localStorage.getItem(KEY) || "[]"); } catch (e) { list = []; }',
    '      if (!win || !win.localStorage) return;\n      var WLS = ' + OWN_LS + '(win);\n      var list = [];\n      try { list = JSON.parse(WLS.getItem(KEY) || "[]"); } catch (e) { list = []; }')
rep("      win.localStorage.setItem(KEY, JSON.stringify(list.slice(0, 12)));", "      WLS.setItem(KEY, JSON.stringify(list.slice(0, 12)));")

# 3. THE THEME CHANNEL between The Forge's own windows
rep('window.__cdThemeCh = new BroadcastChannel("carpe-diem-theme");', 'window.__cdThemeCh = new BroadcastChannel("the-forge-theme");')

# 4. THE LIBRARY'S ENTRY FOR THE FORGE'S OWN COPY: its preview reads Night from the_forge_v1 (the 'cd' entry keeps Carpe Diem's)
mm = list(re.finditer(r"identity:\{key:'the_forge'\}, ship:\{route:'templates'\},(\s+)preview:\{night:\{store:'carpe_diem_offline_v1',", s))
if len(mm) != 1:
    raise SystemExit("the library's entry for The Forge was found %d times" % len(mm))
m4 = mm[0]
s = s[:m4.start()] + m4.group(0).replace("store:'carpe_diem_offline_v1'", "store:'the_forge_v1'") + s[m4.end():]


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


# 5. THE LOADING BAR'S MAP
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())


# 6. THE FULL PAGE: the apps it carries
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
# the own copy without its places' blocks, which the library puts back from the page (5. above); each is put back exactly, or the copy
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


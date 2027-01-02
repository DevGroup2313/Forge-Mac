"""Pass 681 of the Forge: Ingenium 9.19 and The Offline Project 20 carried, and the library keeps a large page in pieces.

The owner's words (1 January 2027): "I want Ingenium's copy inside of the Forge and all of the other apps' copies to be updated to
their latest versions inside of the Forge. ... Please make that a rule for both apps so that they are always properly updated and always
carry the latest apps for all of their editions, not just main editions and also for all of my devices, not just the mac and windows."

Since 680, Ingenium released 9.19 (The Offline Project among her apps on every page, in every language, with its own Author Studio; The
Forge 679 and its demonstration in its library), and The Offline Project released build 20 (Ingenium 9.19's committee demo in its
Ingenium room). Ingenium carries The Forge and The Forge carries Ingenium, so one copy is always a build behind: 681 carries Ingenium
9.19, released before it, and Ingenium carries The Forge 679 until its next release.

Ingenium 9.19's lean page is 134,404,598 bytes. Chromium (the Windows app's WebView2, the Fire and Android apps' WebView) refuses one
IndexedDB record larger than 133,169,152 bytes, so the library could not keep it in one record as it kept 9.18 (130.7 MB). The library
now keeps a page larger than 64 MiB in pieces, and reads, moves and drops it whole; a smaller page is kept in one record, as before.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 681, 9t13;
  2. Ingenium's fingerprint first among the owner's apps (forge-trust-shas), then those named before (as 680);
  3. The Offline Project's row and card name the build carried beside the page (OP_BUILD);
  4. the library keeps a page larger than 64 MiB in pieces (cd-applib-js);
  5. the loading bar's map (as 643), the full page (Carpe Diem, Inkwell and Clavis as 680 carries them, each checked by its length and
     fingerprint; Ingenium; its own new lean page) and the repositories' form (forge_parts.py split), each checked to make the full
     page again.

usage:
  forge681.py THE_FORGE_680_FULL.html INGENIUM_LEAN.html OP_BUILD OUT_DIR
THE_FORGE_680_FULL.html is the 680 page made whole from its parts (forge_parts.py join, byte for byte). INGENIUM_LEAN.html is
lean_ingenium.py's page from Ingenium's page as its apps carry it. OP_BUILD is the build of The Offline Project laid beside the page
(forge_op_681.py). It reads nothing but those two pages and this folder."""
import base64
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys

STAMP, PASS, DATE = "9t13", "681", "2027-01-02"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t12", "680", "2027-01-02"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 5:
    sys.exit(__doc__)
src, ing_p, op_build, out_dir = sys.argv[1:5]
if not re.fullmatch(r"\d{1,4}", op_build):
    sys.exit("OP_BUILD: a build number")
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given or ' data-defer="the_forge_parts/' in given:
    raise SystemExit("give the 680 page made whole (forge_parts.py join): it carries its apps")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))


def carried(ident):
    """an app the 680 page carries, checked against its size and fingerprint (as 679)"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 680 page does not carry " + ident)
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
        raise SystemExit(ident + ": not the copy the 680 page names")
    return raw.decode("utf-8"), want, m.group(0)


s, _, _ = carried("forge-bi-self")
if 'pass:"%s"' % PREV_PASS not in s or 'id="forge-679-op"' not in s or "forge-bi-clavis" not in given:
    raise SystemExit("this is not the 680 page")
KEEP = {}
for ident in ("forge-bi-cd", "forge-bi-inkwell", "forge-bi-clavis"):
    _, want, block = carried(ident)
    KEEP[ident] = (want, block)
    print("  keeps %s %s as 680 carries it (%d bytes)" % (want["title"], want["version"], want["size"]))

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
    raise SystemExit("Ingenium: 680 already carries this copy")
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

# 3. THE OFFLINE PROJECT'S BUILD, in its row and its card
m = re.search(r"var OPB='(\d+)',", s)
if not m or s.count(m.group(0)) != 1:
    raise SystemExit("the Offline Project's build was not found once")
rep(m.group(0), "var OPB='%s'," % op_build)
print("  The Offline Project: build %s (it was %s)" % (op_build, m.group(1)))

# 4. THE LIBRARY KEEPS A LARGE PAGE IN PIECES. Chromium (the Windows app's WebView2, the Fire and Android apps' WebView) refuses one
# IndexedDB record larger than 133,169,152 bytes ("The serialized keys and/or value are too large"). Ingenium 9.18's lean page
# (130,717,622 bytes) fitted; 9.19's (134,404,598 bytes) does not, so the library could not keep it. A page larger than PIECE is now
# kept as a head record naming its pieces, each piece its own record; it is read back whole, and moved and dropped with its pieces.
# A smaller page is kept in one record, as before, and copies kept by earlier builds are read as before.
PIECES_JS = (r"""/* 680 (2 January 2027): Chromium keeps at most 127 MiB in one IndexedDB record, and Ingenium 9.19's page is larger, so a page
   larger than PIECE is kept in pieces: its own record names them, and each piece is a record of its own (id#001, id#002...). */
var PIECE=64*1048576;
function pieceKey(id,i){ return id+'#'+('00'+i).slice(-3); }
function pieceRange(id){ return IDBKeyRange.bound(id+'#', id+'#\uffff'); }
function putBytes(bs, id, u8){ bs.delete(pieceRange(id));
  if(u8.byteLength<=PIECE){ bs.put({id:id, bytes:own(u8)}); return; }
  var n=Math.ceil(u8.byteLength/PIECE);
  for(var i=0;i<n;i++) bs.put({id:pieceKey(id,i+1), bytes:u8.slice(i*PIECE, Math.min(u8.byteLength,(i+1)*PIECE)).buffer});
  bs.put({id:id, parts:n, piece:PIECE, size:u8.byteLength}); }
function movePieces(bs, r, from, to, then){ bs.delete(pieceRange(to));
  if(!r.parts){ bs.put({id:to, bytes:r.bytes}); then(); return; }
  var left=r.parts; for(var i=1;i<=r.parts;i++) (function(i){ var g=bs.get(pieceKey(from,i));
    g.onsuccess=function(){ if(g.result) bs.put({id:pieceKey(to,i), bytes:g.result.bytes}); if(--left===0){ bs.put({id:to, parts:r.parts, piece:r.piece, size:r.size}); then(); } }; })(i); }
function bytesOf(id){ return dbOpen().then(function(d){ return new Promise(function(res,rej){ var t=d.transaction('bytes','readonly'), bs=t.objectStore('bytes'), q=bs.get(id);
  q.onsuccess=function(){ var r=q.result; if(!r){ res(null); return; } if(!r.parts){ res(r.bytes); return; }
    var out=new Uint8Array(r.size), left=r.parts, bad=false;
    for(var i=1;i<=r.parts;i++) (function(i){ var g=bs.get(pieceKey(id,i));
      g.onsuccess=function(){ var b=g.result&&g.result.bytes, at=(i-1)*r.piece;
        if(!b || (i<r.parts && b.byteLength!==r.piece) || (i===r.parts && at+b.byteLength!==r.size)) bad=true; else out.set(new Uint8Array(b), at);
        if(--left===0) res(bad?null:out.buffer); };
      g.onerror=function(){ rej(g.error); }; })(i); };
  q.onerror=function(){ rej(q.error); }; }); }); }""")
rep("""function bytesOf(id){ return dbOpen().then(function(d){ return new Promise(function(res,rej){ var t=d.transaction('bytes','readonly'), q=t.objectStore('bytes').get(id);
  q.onsuccess=function(){ res(q.result?q.result.bytes:null); }; q.onerror=function(){ rej(q.error); }; }); }); }""", PIECES_JS)
rep("""  function write(){ put=Object.assign({},m,{id:m.app+':'+slot, slot:slot, at:Date.now()}); ms.put(put); bs.put({id:put.id, bytes:own(u8)}); }""",
    """  function write(){ put=Object.assign({},m,{id:m.app+':'+slot, slot:slot, at:Date.now()}); ms.put(put); putBytes(bs, put.id, u8); }""")
rep("""      if(old && old.sha256!==m.sha256){ var gb=bs.get(nid); gb.onsuccess=function(){ if(gb.result){ moved=Object.assign({},old,{id:eid, slot:'earlier'}); ms.put(moved); bs.put({id:eid, bytes:gb.result.bytes}); } write(); }; }""",
    """      if(old && old.sha256!==m.sha256){ var gb=bs.get(nid); gb.onsuccess=function(){ var r=gb.result; if(!r){ write(); return; } moved=Object.assign({},old,{id:eid, slot:'earlier'}); ms.put(moved); movePieces(bs, r, nid, eid, write); }; }""")
rep("""t.objectStore('meta').delete(id); t.objectStore('bytes').delete(id);""",
    """t.objectStore('meta').delete(id); t.objectStore('bytes').delete(id); t.objectStore('bytes').delete(pieceRange(id));""")
print("  the library keeps a page larger than 64 MiB in pieces")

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


# 5. THE FULL PAGE AND THE REPOSITORIES' FORM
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
    raise SystemExit("the page would not carry the same apps as 680: %s" % [a["id"] for a in metas])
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

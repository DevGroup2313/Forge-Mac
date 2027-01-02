"""Pass 679 of the Forge: Clavis among the apps it carries, The Offline Project carried whole, and the Editor's switch raised.

The owner's words (2 January 2027), asked how The Forge should hold The Offline Project: "Carry it whole". Then: "I also want for
Clavis to be added to the Forge in addition to the Offline Project." Of the switch's list (picture 64): "Please remove the light blue
shading of the selected app from the panel list and instead give it the animated popped out 3D raised upon hover look to match all
of my other apps." Of the two ways shown for the chosen app (pictures 67 and 68): "B flat with a tick". Previewed live before it was
built (her rule), drawn from The Forge's own measured surfaces.

What it does, each change found exactly once or the pass stops:
  1. the build stamp: 679, 9t11;
  2. Clavis carried: its own page as released (Clavis 224, Clavis-Mac at its release commit), checked as it goes in; its
     fingerprint first among the owner's apps (forge-trust-shas); the library keeps it (LIB_APPS); the Editor knows it (FORGE_APPS,
     its package name), its seal by Day and by Night, its row in the EDITING switch; the words that said four apps say five;
  3. the switch's rows: every row flat at rest, raised under the pointer and sunk when pressed, the chosen app flat with a tick and
     bold ink, no blue fill, by Day and by Night (and no motion for those who ask their device for less);
  4. The Offline Project's row: its shield by Day and by Night, its build, "carried whole"; choosing it shows its card in the
     Editor's preview, whose key opens it in a full view of its own inside The Forge's window, with a key to come back: over The
     Forge on a Mac and on Windows (The Forge stays as it was beneath; never a second native window, which The Forge avoids on both,
     CarpeApiSingle), in place of it on the Fire tablet, the iPhone and the iPad; on Windows the app serves it on a fixed local
     port of its own (offline_project_url), since a page opened from the disk cannot run its rooms;
  5. the loading bar's map (as 643), the full page (the apps 678 carries as they were, Clavis, its own new lean page), and the
     repositories' form (forge_parts.py split, with Clavis's block), each checked to make the full page again.

usage:
  forge679.py THE_FORGE_678_FULL.html CLAVIS.html SEALS.json OP_BUILD OUT_DIR
THE_FORGE_678_FULL.html is the 678 page made whole from its parts (forge_parts.py join, byte for byte). CLAVIS.html is Clavis's page
as released. SEALS.json holds Clavis's seals (its astrolabe, as its own app icon shows it: icons/seal-192.png and icons/seal-night-192.png at
the commit its 224 was built from, 97d7438; not art/seal/128, which at the commit its release tag names is its old seal of 20 November) and The Offline Project's shield (from its
own hall, by Day and by Night), as data addresses. OP_BUILD is the build of The Offline Project the repositories carry. It reads
nothing but those files and this folder."""
import base64
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys

STAMP, PASS, DATE = "9t11", "679", "2027-01-02"
PREV_STAMP, PREV_PASS, PREV_DATE = "9t10", "678", "2027-01-01"
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 6:
    sys.exit(__doc__)
src, clavis_p, seals_p, op_build, out_dir = sys.argv[1:6]
if not re.fullmatch(r"\d{1,4}", op_build):
    sys.exit("OP_BUILD: a build number")
given = open(src, encoding="utf-8").read()
if 'id="forge-bi-meta"' not in given or ' data-defer="the_forge_parts/' in given:
    raise SystemExit("give the 678 page made whole (forge_parts.py join): it carries its apps")
META = json.loads(re.search(r'<script type="application/json" id="forge-bi-meta">(.*?)</script>', given, re.S).group(1))
SEALS = json.load(open(seals_p, encoding="utf-8"))
for k in ("clavis_day", "clavis_night", "op_day", "op_night"):
    if not re.fullmatch(r"data:image/png;base64,[A-Za-z0-9+/=]+", SEALS.get(k, "")):
        raise SystemExit("SEALS.json: %s is not a PNG data address" % k)


def carried(ident):
    """an app the 678 page carries, checked against its size and fingerprint (as 678)"""
    m = re.search(r'<script type="forge/b64" id="%s">([^<]*)</script>' % re.escape(ident), given)
    if not m:
        raise SystemExit("the 678 page does not carry " + ident)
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
        raise SystemExit(ident + ": not the copy the 678 page names")
    return raw.decode("utf-8"), want, m.group(0)


s, _, _ = carried("forge-bi-self")
if 'pass:"%s"' % PREV_PASS not in s:
    raise SystemExit("this is not the 678 page")
KEEP = {}
for ident in ("forge-bi-ingenium", "forge-bi-cd", "forge-bi-inkwell"):
    _, want, block = carried(ident)
    KEEP[ident] = (want, block)
    print("  keeps %s %s as 678 carries it (%d bytes)" % (want["title"], want["version"], want["size"]))


# CLAVIS, checked here as it goes in: its own page, its title, the marks only its page carries, and nothing from outside
clavis_t = open(clavis_p, encoding="utf-8").read()
if (not re.search(r"<title>\s*Clavis\s*</title>", clavis_t[:400000]) or 'name="apple-mobile-web-app-title" content="Clavis"' not in clavis_t
        or re.search(r"<section\b[^>]*\sid=\"section-forge\"", clavis_t) or "var ING_VERSION=" in clavis_t):
    raise SystemExit("Clavis: not its page")
if re.search(r"<script[^>]+src=[\"']https?://[^\"']*claude\.ai", clavis_t[:20000]):
    raise SystemExit("Clavis: carries a script from outside that does not belong")
CLAVIS = {"key": "clavis", "title": "Clavis", "version": "224", "build": "", "date": "2027-01-01", "name": "Clavis.html"}
print("  Clavis: %s, %d bytes" % (CLAVIS["version"], len(clavis_t.encode("utf-8"))))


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

# 2. CLAVIS: the library keeps it, the Editor knows it, its seal, its row, and the words that counted four apps
rep("var LIB_APPS=['cd','forge','inkwell','ingenium'],", "var LIB_APPS=['cd','forge','inkwell','ingenium','clavis'],")
rep("  inkwell: { rank:3, name:'Inkwell',",
    "  clavis: { rank:3, name:'Clavis', the:'Clavis', short:'Clavis', fr:{name:'Clavis', the:'Clavis', of:'de Clavis'},\n"
    "    note:'the search engine, with its surfaces', noteFr:'le moteur de recherche, avec ses surfaces',\n"
    "    sign:'<code>&lt;title&gt;Clavis&lt;/title&gt;</code>',\n"
    "    detect:function(h,head,title){ return /^\\s*Clavis\\b/i.test(title) && h.indexOf('apple-mobile-web-app-title\" content=\"Clavis\"')>=0; },\n"
    "    surfaces:[], caps:{pages:false}, store:'author:clavis', previewSub:'clavis:', exportName:'clavis_edits.json', fileName:'Clavis.html',\n"
    "    previewSeed:{},\n"
    "    find:'search, results, shelf, settings', findFr:'recherche, résultats, étagère, réglages', nomatch:'search, results, shelf or settings', nomatchFr:'recherche, résultats, étagère ou réglages',\n"
    "    version:function(h){ return ''; },\n"
    "    identity:{key:'clavis', id:'com.yannieforest.clavis'},\n"
    "    defs:{} },\n"
    "  inkwell: { rank:3, name:'Inkwell',")
rep("  inkwell:{title:'Inkwell', id:'studio.inkwell.app'}\n};",
    "  inkwell:{title:'Inkwell', id:'studio.inkwell.app'},\n  clavis:{title:'Clavis', id:'com.yannieforest.clavis'}\n};")
rep('var SEALS={"cd": {"day": ', 'var SEALS={"clavis": {"day": "%s", "night": "%s"}, "cd": {"day": ' % (SEALS["clavis_day"], SEALS["clavis_night"]))
rep('data-app="ingenium">Ingenium</button><button type="button" data-app="any">Another app</button>',
    'data-app="ingenium">Ingenium</button><button type="button" data-app="clavis">Clavis</button><button type="button" data-app="any">Another app</button>')
rep("Choose the app at the top (Editing): Carpe Diem, The Forge, Inkwell or Ingenium. The Forge carries all four inside it and keeps them on this device on its first start, so choosing one opens it at once.",
    "Choose the app at the top (Editing): Carpe Diem, The Forge, Inkwell, Ingenium or Clavis. The Forge carries all five inside it and keeps them on this device on its first start, so choosing one opens it at once. The Offline Project is in the same list: it opens whole, with its own Author Studio.", 2)
rep("Choisissez l’app en haut (Édition) : Carpe Diem, La Forge, Inkwell ou Ingenium. La Forge les porte toutes les quatre en elle et les garde sur cet appareil à son premier démarrage : en choisir une l’ouvre aussitôt.",
    "Choisissez l’app en haut (Édition) : Carpe Diem, La Forge, Inkwell, Ingenium ou Clavis. La Forge les porte toutes les cinq en elle et les garde sur cet appareil à son premier démarrage : en choisir une l’ouvre aussitôt. The Offline Project est dans la même liste : il s’ouvre en entier, avec son propre Atelier d’auteur.", 2)
rep("The Forge keeps copies of the four apps it knows.", "The Forge keeps copies of the five apps it knows.")
rep("La Forge garde des copies des quatre apps qu’elle connaît.", "La Forge garde des copies des cinq apps qu’elle connaît.")
rep("Your four apps</h4><p>The Forge carries Carpe Diem, Inkwell and Ingenium inside it, with a copy of itself.",
    "Your apps</h4><p>The Forge carries Carpe Diem, Inkwell, Ingenium and Clavis inside it, with a copy of itself, and The Offline Project whole.")
rep("Vos quatre apps</h4><p>La Forge porte en elle Carpe Diem, Inkwell et Ingenium, avec une copie d’elle-même.",
    "Vos apps</h4><p>La Forge porte en elle Carpe Diem, Inkwell, Ingenium et Clavis, avec une copie d’elle-même, et The Offline Project en entier.")

# 3 and 4. THE SWITCH'S ROWS, AND THE OFFLINE PROJECT'S ROW AND CARD
W = "html body.forge-app #section-forge#section-forge#section-forge #edAppRow > #edAppSeg > button"
N = "html body.forge-app[data-theme=\"night\"] #section-forge#section-forge#section-forge #edAppRow > #edAppSeg > button"
CSS = """
<style id="forge-679-css">
/* The Forge 679 (2 January 2027). Her words, on the Editor's switch: "remove the light blue shading of the selected app from the panel
   list and instead give it the animated popped out 3D raised upon hover look to match all of my other apps"; of the two ways shown,
   "B flat with a tick". Every row lies flat; the row under the pointer rises in The Forge's own key face, edge and lip, and sinks when
   pressed; the chosen app lies flat, in bold ink, with a tick. No blue fill. By Day and by Night. */
W{background:transparent!important;border:1px solid transparent!important;box-shadow:none!important;transform:none!important;color:rgb(57,66,76)!important;transition:transform .14s ease,box-shadow .14s ease,background-color .14s ease,border-color .14s ease!important}
W:hover{transform:translateY(-2px)!important;background:#f7f8fa!important;border-color:rgba(23,87,122,.26)!important;box-shadow:inset 0 -1.5px 0 rgba(10,30,46,.16),0 2px 0 rgba(10,30,46,.3),0 4px 5px rgba(10,30,46,.2),0 9px 14px rgba(10,30,46,.13)!important}
W:active{transform:translateY(0)!important;box-shadow:inset 0 -1px 0 rgba(10,30,46,.12),0 1px 0 rgba(10,30,46,.25),0 2px 3px rgba(10,30,46,.15)!important}
W[aria-pressed="true"]{color:rgb(18,22,25)!important}
W[aria-pressed="true"] .edapp-n{font-weight:700!important}
W[aria-pressed="true"]::after{content:"\\2713";flex:0 0 auto;margin-left:10px;font:700 14px/1 var(--cd-sans,system-ui,sans-serif);color:inherit}
N{color:rgb(163,173,183)!important}
N:hover{background:rgb(27,33,41)!important;border-color:rgba(255,255,255,.12)!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.07),inset 0 -2px 0 rgba(0,0,0,.5),0 2px 0 rgba(0,0,0,.8),0 4px 5px rgba(0,0,0,.6),0 9px 14px rgba(0,0,0,.45)!important}
N:active{box-shadow:inset 0 1px 0 rgba(255,255,255,.05),inset 0 -1px 0 rgba(0,0,0,.4),0 1px 0 rgba(0,0,0,.7)!important}
N[aria-pressed="true"]{color:rgb(226,230,234)!important}
@media (prefers-reduced-motion:reduce){W{transition:none!important}}
#edAppSeg .edapp-opseal{border-radius:0!important;object-fit:contain}
#edAppSeg .edapp-op-s{font:400 11px/1.2 var(--cd-sans,system-ui,sans-serif);opacity:.72;white-space:nowrap;flex:0 0 auto;margin-left:6px}
@media (max-width:420px){#edAppSeg .edapp-op-s{display:none}}
/* The Offline Project's card, in the Editor's preview */
#forgeOpCard{position:absolute;left:0;top:0;right:0;bottom:0;z-index:6;display:flex;align-items:center;justify-content:center;padding:28px;box-sizing:border-box;background:#fff;border-radius:inherit}
#forgeOpCard[hidden]{display:none}
#forgeOpCard .fo-card{position:relative;max-width:440px;text-align:center;padding:28px 30px 24px;border-radius:14px;box-sizing:border-box;background:#f7f8fa;color:rgb(18,22,25);border:1px solid rgba(23,87,122,.18);box-shadow:0 3px 4px rgba(10,30,46,.14),0 8px 14px rgba(10,30,46,.09)}
#forgeOpCard .fo-seal{width:60px;height:80px;display:block;margin:0 auto 12px;object-fit:contain}
#forgeOpCard .fo-seal.night{display:none}
#forgeOpCard h2{margin:0 0 6px;font:700 20px/1.25 Georgia,"Times New Roman",serif}
#forgeOpCard p{margin:0 0 10px;font-size:13.5px;line-height:1.5}
#forgeOpCard .fo-small{font-size:12.5px;opacity:.8}
#forgeOpCard .fo-key{cursor:pointer;margin-top:8px;padding:9px 16px;font:500 12.5px/1 var(--cd-sans,system-ui,sans-serif);color:rgb(18,22,25);background:rgb(247,248,250);border:1px solid rgba(23,87,122,.26);border-radius:8px;box-shadow:inset 0 -1.5px 0 rgba(10,30,46,.16),0 2px 0 rgba(10,30,46,.3),0 4px 5px rgba(10,30,46,.2),0 9px 14px rgba(10,30,46,.13);transition:transform .14s ease,box-shadow .14s ease}
#forgeOpCard .fo-key:hover{transform:translateY(-2px)}
#forgeOpCard .fo-key:active{transform:translateY(0);box-shadow:inset 0 -1px 0 rgba(10,30,46,.12),0 1px 0 rgba(10,30,46,.25)}
#forgeOpCard .fo-x{position:absolute;top:8px;right:8px;width:30px;height:30px;border-radius:8px;border:1px solid transparent;background:transparent;color:inherit;font:600 16px/1 var(--cd-sans,system-ui,sans-serif);cursor:pointer;transition:transform .14s ease,box-shadow .14s ease}
#forgeOpCard .fo-x:hover{transform:translateY(-2px);background:rgb(247,248,250);border-color:rgba(23,87,122,.26);box-shadow:0 2px 0 rgba(10,30,46,.3),0 4px 5px rgba(10,30,46,.2)}
#forgeOpCard .fo-say{min-height:1.2em;margin:10px 0 0;font-size:12.5px}
body[data-theme="night"] #forgeOpCard{background:#000}
body[data-theme="night"] #forgeOpCard .fo-card{background:rgb(21,26,32);color:rgb(226,230,234);border-color:rgba(255,255,255,.12);box-shadow:0 4px 5px rgba(0,0,0,.6),0 9px 14px rgba(0,0,0,.45)}
body[data-theme="night"] #forgeOpCard .fo-seal.day{display:none}
body[data-theme="night"] #forgeOpCard .fo-seal.night{display:block}
body[data-theme="night"] #forgeOpCard .fo-key{color:rgb(226,230,234);background:rgb(21,26,32);border-color:rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.07),inset 0 -2px 0 rgba(0,0,0,.5),0 2px 0 rgba(0,0,0,.8),0 4px 5px rgba(0,0,0,.6),0 9px 14px rgba(0,0,0,.45)}
body[data-theme="night"] #forgeOpCard .fo-x:hover{background:rgb(27,33,41);border-color:rgba(255,255,255,.12);box-shadow:0 2px 0 rgba(0,0,0,.8),0 4px 5px rgba(0,0,0,.6)}
@media (prefers-reduced-motion:reduce){#forgeOpCard .fo-key,#forgeOpCard .fo-x{transition:none}}
/* The Offline Project's full view inside The Forge's window; The Forge stays as it was beneath it */
#forgeOpView{position:fixed;top:0;left:0;right:0;bottom:0;z-index:2147483000;background:#f6f1e8}
#forgeOpView[hidden]{display:none}
#forgeOpView iframe{position:absolute;top:0;left:0;width:100%;height:100%;border:0;display:block;background:transparent}
#forgeOpView .fov-back{position:absolute;left:14px;bottom:14px;z-index:1;cursor:pointer;padding:8px 14px;font:600 12.5px/1 var(--cd-sans,system-ui,sans-serif);color:rgb(18,22,25);background:rgb(247,248,250);border:1px solid rgba(23,87,122,.26);border-radius:999px;box-shadow:inset 0 -1.5px 0 rgba(10,30,46,.16),0 2px 0 rgba(10,30,46,.3),0 4px 5px rgba(10,30,46,.2)}
#forgeOpView .fov-back[hidden]{display:none}
html.forge-op-open,html.forge-op-open body{overflow:hidden!important}
body[data-theme="night"] #forgeOpView{background:#12101a}
body[data-theme="night"] #forgeOpView .fov-back{color:rgb(226,230,234);background:rgb(21,26,32);border-color:rgba(255,255,255,.12);box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 2px 0 rgba(0,0,0,.8),0 4px 5px rgba(0,0,0,.6)}
</style>""".replace("W{", W + "{").replace("W:", W + ":").replace("W[", W + "[").replace("N{", N + "{").replace("N:", N + ":").replace("N[", N + "[")
CSS = CSS.replace("@media (prefers-reduced-motion:reduce){" + W + "{", "@media (prefers-reduced-motion:reduce){" + W + "{")
JS = """
<script id="forge-679-op">
/* The Forge 679 (2 January 2027): The Offline Project carried whole (her word: "Carry it whole"). Its row in the Editor's switch, its
   card in the preview, and the key that opens it: a window of its own on a Mac and on Windows, The Forge's own view on the Fire
   tablet, the iPhone and the iPad (with a key to come back), a tab of its own in a browser. It is not one of the apps the Editor
   changes: it has its own Author Studio inside it, so choosing it leaves the app being edited as it was. */
(function(){ 'use strict';
  var OPB='__OPB__', SEAL={day:'__OPD__', night:'__OPN__'}, URL0='the_offline_project/index.html';
  function fr(){ return document.documentElement.lang==='fr'; }
  function T(en,f){ return fr()?f:en; }
  function el(i){ return document.getElementById(i); }
  /* the row only where The Forge carries The Offline Project: a page that carries its apps (forge-bi-meta), not a lean copy (the one
     Ingenium's library carries, or The Forge's own copy of itself) and not The Forge's demonstration (forge-demo-639) */
  function carried(){ return !!document.getElementById('forge-bi-meta') && !document.getElementById('forge-demo-639'); }
  function row(){ var seg=el('edAppSeg'); if(!seg) return null; var b=seg.querySelector('button[data-op]');
    if(!carried()){ if(b && b.parentNode) b.parentNode.removeChild(b); return null; }
    if(!b){ b=document.createElement('button'); b.type='button'; b.setAttribute('data-op','1'); b.setAttribute('aria-pressed','false');
      var any=seg.querySelector('button[data-app="any"]'); seg.insertBefore(b, any||null); b.addEventListener('click', function(){ show(); }); }
    return b; }
  function paintRow(){ var b=row(); if(!b) return;
    var want='<img class="edapp-seal day edapp-opseal" alt="" aria-hidden="true" src="'+SEAL.day+'"><img class="edapp-seal night edapp-opseal" alt="" aria-hidden="true" src="'+SEAL.night+'">'
      +'<span class="edapp-n">The Offline Project</span><small class="edapp-op-s">'+OPB+T(' · carried whole',' · portée en entier')+'</small>';
    if(b.__p!==want){ b.__p=want; b.innerHTML=want; } b.title=T('The Offline Project, carried whole inside The Forge, with its own Author Studio','The Offline Project, porté en entier dans La Forge, avec son propre Atelier d’auteur'); }
  function host(){ var f=el('frame'); return f&&f.parentElement; }
  function card(){ var h=host(); if(!h) return null; var c=el('forgeOpCard'); if(c) return c;
    if(getComputedStyle(h).position==='static') h.style.position='relative';
    c=document.createElement('div'); c.id='forgeOpCard'; c.hidden=true; c.setAttribute('role','dialog'); c.setAttribute('aria-modal','false'); h.appendChild(c); return c; }
  function paintCard(){ var c=card(); if(!c) return;
    c.setAttribute('aria-label','The Offline Project');
    c.innerHTML='<div class="fo-card"><button type="button" class="fo-x" aria-label="'+T('Close','Fermer')+'">\\u00d7</button>'
      +'<img class="fo-seal day" alt="" aria-hidden="true" src="'+SEAL.day+'"><img class="fo-seal night" alt="" aria-hidden="true" src="'+SEAL.night+'">'
      +'<h2>The Offline Project</h2>'
      +'<p>'+T('Build '+OPB+': its hall, its five rooms and its own Author Studio, in every language, carried whole inside The Forge.','Build '+OPB+' : son hall, ses cinq salles et son propre Atelier d’auteur, dans chaque langue, portés en entier dans La Forge.')+'</p>'
      +'<p class="fo-small">'+T('It opens in a full view of its own inside The Forge, with a key to come back to The Forge. Strict or Flexible editing, your versions and your history stay on this device.','Il s’ouvre dans une vue entière à lui, dans La Forge, avec une touche pour revenir à La Forge. Édition stricte ou souple, vos versions et votre historique restent sur cet appareil.')+'</p>'
      +'<button type="button" class="fo-key">'+T('Open The Offline Project','Ouvrir The Offline Project')+'</button><p class="fo-say" role="status" aria-live="polite"></p></div>';
    c.querySelector('.fo-x').addEventListener('click', function(){ hide(); });
    c.querySelector('.fo-key').addEventListener('click', function(){ open(); }); }
  function say(t){ var c=el('forgeOpCard'), p=c&&c.querySelector('.fo-say'); if(p) p.textContent=t||''; }
  function show(){ paintCard(); var c=el('forgeOpCard'); if(!c) return; c.hidden=false; try{ c.querySelector('.fo-key').focus({preventScroll:true}); }catch(e){} }
  function hide(){ var c=el('forgeOpCard'); if(c) c.hidden=true; }
  function inPlace(){ var ua=navigator.userAgent||''; return location.protocol==='carpe-app:' || location.hostname==='appassets.androidplatform.net' || /Android|iPhone|iPad|iPod/i.test(ua) || (navigator.maxTouchPoints>1 && /Macintosh/.test(ua)); }
  function open(){ say('');
    var api=window.pywebview && window.pywebview.api, bad=T('The Offline Project could not be opened.','The Offline Project n’a pas pu s’ouvrir.');
    if(api && typeof api.offline_project_url==='function'){
      Promise.resolve(api.offline_project_url()).then(function(r){ if(r && r.url) view(r.url); else say((r && r.why) || bad); }, function(){ say(bad); });
      return; }
    var u=URL0+'?from=forge';
    if(inPlace()){ location.href=withLook(u); return; }
    if(/^https?:$/.test(location.protocol)){ view(u); return; }
    var w=null; try{ w=window.open(withLook(u),'_blank'); }catch(e){}
    if(!w) location.href=withLook(u); }
  /* The Forge's look, Day or Night, handed to the hall, which takes it as the device's (forge-look-js in its copy) */
  function look(){ var t=(document.body && document.body.getAttribute('data-theme')) || document.documentElement.getAttribute('data-theme') || '';
    return (t==='night' || t==='dark') ? 'night' : 'day'; }
  function withLook(u){ return u+(u.indexOf('?')>=0 ? '&' : '?')+'look='+look(); }
  function tell(){ var o=el('forgeOpView'), f=o && o.querySelector('iframe');
    if(f && f.contentWindow){ try{ f.contentWindow.postMessage({forge:'look', look:look()}, '*'); }catch(e){} } }
  var READY=false, T0=null;
  function view(u){ var o=el('forgeOpView');
    if(!o){ o=document.createElement('div'); o.id='forgeOpView'; o.hidden=true;
      o.innerHTML='<iframe title="The Offline Project" allow="fullscreen *; clipboard-write *"></iframe><button type="button" class="fov-back" hidden>\u2039 '+T('The Forge','La Forge')+'</button>';
      document.body.appendChild(o); o.querySelector('.fov-back').addEventListener('click', closeView); }
    var f=o.querySelector('iframe'); if(o.getAttribute('data-base')!==u){ READY=false; o.setAttribute('data-base', u); f.setAttribute('src', withLook(u)); } else tell();
    o.hidden=false; document.documentElement.classList.add('forge-op-open'); hide();
    clearTimeout(T0); T0=setTimeout(function(){ if(!READY) o.querySelector('.fov-back').hidden=false; }, 20000); }
  function closeView(){ var o=el('forgeOpView'); if(o) o.hidden=true; document.documentElement.classList.remove('forge-op-open'); }
  window.addEventListener('message', function(e){ var d=e && e.data; if(!d || typeof d!=='object') return;
    if(d.forge==='op-close') closeView();
    if(d.forge==='op-ready'){ READY=true; var o=el('forgeOpView'); if(o) o.querySelector('.fov-back').hidden=true; tell(); } });
  window.__forgeOP={ open:open, show:show, hide:hide, close:closeView, build:OPB };
  function boot(){ paintRow(); var seg=el('edAppSeg');
    if(seg){ try{ new MutationObserver(function(){ if(!seg.querySelector('button[data-op]')) paintRow(); }).observe(seg,{childList:true}); }catch(e){} }
    try{ new MutationObserver(function(){ paintRow(); if(el('forgeOpCard') && !el('forgeOpCard').hidden) paintCard(), (el('forgeOpCard').hidden=false); }).observe(document.documentElement,{attributes:true,attributeFilter:['lang']}); }catch(e){}
    document.addEventListener('keydown', function(e){ if(e.key==='Escape'){ if(el('forgeOpView') && !el('forgeOpView').hidden) closeView(); else hide(); } });
    /* when The Forge's look turns (by her, or by Auto while nobody touches it), the hall turns with it at once */
    try{ var mo=new MutationObserver(function(){ tell(); }); mo.observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
      if(document.body) mo.observe(document.body,{attributes:true,attributeFilter:['data-theme']}); }catch(e){} }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
</script>""".replace("__OPB__", op_build).replace("__OPD__", SEALS["op_day"]).replace("__OPN__", SEALS["op_night"])
k = s.rfind("</body>")
if k < 0:
    raise SystemExit("the lean page has no </body>")
s = s[:k] + CSS + JS + "\n" + s[k:]

# the owner's apps: Clavis's fingerprint first, then those named before (as 649, 678)
m = re.search(r'<script type="application/json" id="forge-trust-shas">(.*?)</script>', s)
if not m or s.count('id="forge-trust-shas"') != 1:
    raise SystemExit("the fingerprints of the owner's apps were not found once")
clavis_sha = hashlib.sha256(clavis_t.encode("utf-8")).hexdigest()
old_shas = json.loads(m.group(1))
shas = [clavis_sha] + [h for h in old_shas if h != clavis_sha]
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


# 5. THE LOADING BAR'S MAP, THE FULL PAGE AND THE REPOSITORIES' FORM
lean = boot_map(s)
os.makedirs(out_dir, exist_ok=True)
open(os.path.join(out_dir, "the_forge_%s_lean.html" % PASS), "w", encoding="utf-8").write(lean)
print("lean", len(lean.encode("utf-8")), hashlib.sha256(lean.encode("utf-8")).hexdigest())
blocks_out, metas = [], []
for ident in ("forge-bi-ingenium", "forge-bi-cd", "forge-bi-inkwell"):
    want, block = KEEP[ident]
    metas.append(want)
    blocks_out.append(block)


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


carry(CLAVIS, clavis_t, "forge-bi-clavis")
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
repo = os.path.join(out_dir, "repository")
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "split", os.path.join(out_dir, "the_forge.html"), repo])
subprocess.check_call([sys.executable, "-I", os.path.join(HERE, "forge_parts.py"), "check", os.path.join(repo, "the_forge.html"), os.path.join(repo, "the_forge_parts")])

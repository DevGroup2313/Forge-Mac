"""The Forge 679 · The Offline Project, carried whole: The Forge's own copy of it, made from the Offline Project's app as released.

Her word (2 January 2027), asked how The Forge should hold The Offline Project: "Carry it whole". So The Forge holds the Offline
Project's hall with its Author Studio (Strict and Flexible editing, every language) and all five rooms, the very folder the Offline
Project's own apps carry (its pack_site.py output for the build given), as a folder of its own beside The Forge's page:
the_offline_project/. This step is the one that brings in a newer copy from the other app (the rule "Each app stands on its own"):
The Forge's builds read only The Forge's own copy, checked by check_op.py.

What it does, each step checked or nothing is written:
  1. every file of the given folder copied, none over 90 MB (GitHub keeps no file over 100 MiB);
  2. its hall checked to carry the Author Studio, its Author key and both editing rules (her words of 1 January 2027: "please make
     sure that this does not happen again");
  3. The Forge's look taken as the device's when the hall is opened from The Forge (?from=forge&look=day|night), at once and
     whenever The Forge's look turns, a look chosen in the hall still winning (forge-look-js, at the top of its head);
  4. a key back to The Forge laid into the hall, shown only when the hall is opened from The Forge (?from=forge), a small raised pill at
     the foot of the window in the hall's own bar colours, by Day and by Night (never in its bar, which it would push past the edge):
     inside The Forge's window it closes the hall's view (a message to The Forge), and in place of
     The Forge (the Fire tablet, the iPhone and the iPad) it goes back;
  4. op_files.json: the build, and the length and SHA-256 of every file, for every device's build to check.

usage: forge_op_679.py PACKED_SITE_DIR BUILD OUT_DIR"""
import hashlib
import json
import os
import re
import shutil
import sys

LIMIT = 90 * 1000 * 1000
if len(sys.argv) != 4:
    sys.exit(__doc__)
src, build, out = sys.argv[1:4]
if not build.isdigit():
    sys.exit("BUILD: a number")
hall_p = os.path.join(src, "index.html")
hall = open(hall_p, encoding="utf-8").read()
NEED = ['"author": true', 'id="ops-css"', 'id="ops-js"', 'akey.id = "authorKey"', "function fixedMode()", "function toCopy()", "function undo()"]
miss = [n for n in NEED if n not in hall]
if miss:
    sys.exit("the hall lacks the Author Studio (%s): it is not carried without it" % ", ".join(miss))
BACK = """
<style id="forge-back-css">
/* The Forge 679: the key back to The Forge, when the hall is opened from it. A small raised pill at the foot of the window, in the
   hall's own bar colours (its variables follow Day and Night), never in the bar itself, whose keys it would push past the edge. */
#forgeBack{position:fixed;left:16px;bottom:16px;z-index:2147480000;display:inline-flex;align-items:center;gap:7px;height:34px;padding:0 14px 0 11px;
  border:0;border-radius:999px;cursor:pointer;font:600 12.5px/1 var(--sans,system-ui,sans-serif);color:var(--tb-ink,#2b2740);background:var(--tb-ground,#f3efe6);
  box-shadow:inset 0 0 0 1px var(--tb-line,rgba(0,0,0,.12)),0 2px 0 rgba(0,0,0,.14),0 6px 14px rgba(0,0,0,.12);transition:transform .14s ease,box-shadow .14s ease,background-color .14s ease}
#forgeBack svg{width:15px;height:15px;color:var(--tb-icon,currentColor)}
#forgeBack:hover{transform:translateY(-2px);color:var(--ink-1,#1d1a2b);background:var(--face-hi,#fffdf8);box-shadow:var(--pop-sm,0 2px 0 rgba(0,0,0,.16),0 8px 18px rgba(0,0,0,.16))}
#forgeBack:active{transform:translateY(0)}
@media (prefers-reduced-motion:reduce){#forgeBack{transition:none}}
@media print{#forgeBack{display:none}}
</style>
<script id="forge-back-js">
(function(){ 'use strict';
  if(!/[?&]from=forge\\b/.test(location.search)) return;
  function add(){ if(!document.body){ setTimeout(add,100); return; } if(document.getElementById('forgeBack')) return;
    var k=document.createElement('button'); k.type='button'; k.id='forgeBack'; k.title='The Forge';
    k.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg><span class="word">The Forge</span>';
    k.addEventListener('click', function(){ if(window.parent && window.parent!==window){ try{ window.parent.postMessage({forge:'op-close'}, '*'); return; }catch(e){} } if(history.length>1) history.back(); else location.href='../the_forge.html'; });
    document.body.appendChild(k);
    if(window.parent && window.parent!==window){ try{ window.parent.postMessage({forge:'op-ready'}, '*'); }catch(e){} } }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', add); else add();
})();
</script>
"""
LOOK = r"""<script id="forge-look-js">
/* The Forge 679: opened from The Forge (?from=forge&look=day|night), the hall takes The Forge's look as the device's, so a Day Forge
   never opens a Night hall (the working rule "Day and Night": no Night panel left in Day, no Day panel left in Night). The hall's own
   Auto follows it at once when The Forge's look turns (The Forge says so by a message); a look chosen in the hall, with its own key,
   still wins, as it does against the device. Nothing else changes. */
(function(){ 'use strict';
  var q=location.search||'', m=/[?&]look=(day|night)(?:&|$)/.exec(q);
  if(!/[?&]from=forge(?:&|$)/.test(q) || !m || !window.matchMedia) return;
  var dark=m[1]==='night', real=window.matchMedia, lists=[];
  function fake(media, wantDark){
    var fns=[], L={ media:media, onchange:null };
    try{ Object.defineProperty(L,'matches',{ get:function(){ return wantDark ? dark : !dark; }, enumerable:true }); }catch(e){ L.matches=wantDark ? dark : !dark; }
    L.addEventListener=function(t,fn){ if(t==='change' && typeof fn==='function' && fns.indexOf(fn)<0) fns.push(fn); };
    L.removeEventListener=function(t,fn){ var i=fns.indexOf(fn); if(i>=0) fns.splice(i,1); };
    L.addListener=function(fn){ L.addEventListener('change',fn); };
    L.removeListener=function(fn){ L.removeEventListener('change',fn); };
    L.dispatchEvent=function(){ return true; };
    L.__fire=function(){ var ev={ type:'change', media:media, matches:(wantDark ? dark : !dark) };
      fns.slice().forEach(function(fn){ try{ fn.call(L,ev); }catch(e){} });
      if(typeof L.onchange==='function'){ try{ L.onchange.call(L,ev); }catch(e){} } };
    lists.push(L); return L; }
  window.matchMedia=function(media){ var s=String(media), k=/prefers-color-scheme\s*:\s*(dark|light)/i.exec(s);
    return k ? fake(s, k[1].toLowerCase()==='dark') : real.call(window, media); };
  function set(look){ var d=(look==='night'); if(d===dark) return; dark=d; lists.forEach(function(L){ L.__fire(); }); }
  window.addEventListener('message', function(e){ var d=e && e.data;
    if(d && typeof d==='object' && d.forge==='look' && (d.look==='day' || d.look==='night')) set(d.look); });
})();
</script>
"""
h = re.search(r"<head[^>]*>", hall, re.I)
if not h or "forge-look-js" in hall:
    sys.exit("the hall: no <head>, or The Forge's look already in it")
hall = hall[:h.end()] + LOOK + hall[h.end():]
k = hall.rfind("</body>")
if k < 0 or "forge-back-js" in hall:
    sys.exit("the hall: no </body>, or a key back already in it")
hall = hall[:k] + BACK + hall[k:]
if os.path.exists(out):
    shutil.rmtree(out)
files = []
for root, dirs, names in os.walk(src):
    dirs.sort()
    for n in sorted(names):
        a = os.path.join(root, n)
        rel = os.path.relpath(a, src).replace(os.sep, "/")
        if rel.startswith(".") or "/." in rel:
            continue
        b = os.path.join(out, rel)
        os.makedirs(os.path.dirname(b), exist_ok=True)
        if rel == "index.html":
            open(b, "w", encoding="utf-8").write(hall)
        else:
            shutil.copyfile(a, b)
        size = os.path.getsize(b)
        if size > LIMIT:
            sys.exit("%s is %d bytes, more than a repository keeps in one file" % (rel, size))
        h = hashlib.sha256()
        with open(b, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        files.append({"path": rel, "size": size, "sha256": h.hexdigest()})
lst = {"format": "forge-offline-project", "build": build, "files": files, "bytes": sum(x["size"] for x in files)}
json.dump(lst, open(os.path.join(out, "op_files.json"), "w", encoding="utf-8"), indent=0)
print("the_offline_project: build %s, %d files, %.1f MB, the largest %.1f MB" % (build, len(files), lst["bytes"] / 1e6, max(x["size"] for x in files) / 1e6))

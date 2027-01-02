"""The lean copy of Ingenium that The Forge 678 carries: Ingenium's page as its apps carry it, without the apps it carries.

A page cannot hold a full copy of an app that holds a full copy of it back, so The Forge carries Ingenium lean (the owner's choice,
18 October 2026: "Lean copies"). Pass 649's lean_ingenium.py left out the three apps Ingenium carried then. Since 8.34 Ingenium
carries more (every block ing-builtin-<key>: The Forge, Inkwell, Carpe Diem, Lakay, Clavis, Phaistos and Lares) and the
Offline Project's two demonstrations (ing-demo-cd, ing-demo-forge), and keeps them beside its page in the repositories; its apps
carry the page whole (Ingenium's own tool: python3 carried.py whole ingenium.html OUT). That whole page is given here, and every
carried app and demonstration is left out of it, in each form a block can have:
  the block itself, in its place                          <script ... id="ing-builtin-cd">...</script>
  its place and its text at the end of the page           <script id="ing-builtin-cd" ... data-defer="#ing-tail:ing-builtin-cd" ...>
                                                          <script id="ing-tail:ing-builtin-cd" ...>...</script>
The picture reader is left out as in 649 (the copy The Forge carries reads pictures with a model that can see, or not at all).
Ingenium's own places to walk in (ing-scene-*), its instruments and everything else stay, byte for byte.
    python3 lean_ingenium.py INGENIUM_WHOLE.html INGENIUM_LEAN.html"""
import json
import re
import sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding="utf-8").read()
if ' data-side="' in s:
    sys.exit("give the page as Ingenium's apps carry it (carried.py whole), not the repositories' form")
ids = sorted(set(re.findall(r'<script\b[^>]*\sid="((?:ing-tail:)?ing-(?:builtin-[a-z0-9-]+|demo-cd|demo-forge))"', s)))
ids = sorted(set(i.replace("ing-tail:", "") for i in ids))
if not any(i.startswith("ing-builtin-") for i in ids):
    sys.exit("this page carries no apps to leave out")
left = []
for ident in ids:
    n = 0
    for pat in (r'<script id="ing-tail:%s"[^>]*>[A-Za-z0-9+/=]*</script>\n?' % re.escape(ident),               # its text, at the end
                r'<script id="%s"[^>]*data-defer="#ing-tail:%s"[^>]*></script>\n?' % (re.escape(ident), re.escape(ident)),  # its place
                r'<script\b[^>]*\sid="%s"[^>]*>[A-Za-z0-9+/=]*</script>\n?' % re.escape(ident)):                # in its place
        s, k = re.subn(pat, "", s)
        n += k
    if n not in (1, 2):
        sys.exit("%s: %d blocks found, not its place and its text" % (ident, n))
    left.append(ident)
for pat in (r'<script id="ing-tail:ing-eyes"[^>]*>[A-Za-z0-9+/=]*</script>\n?', r'<script id="ing-eyes"[^>]*data-defer="#ing-tail:ing-eyes"[^>]*></script>\n?',
            r'<script type="ingenium/b64" id="ing-eyes">[A-Za-z0-9+/=]*</script>\n?', r'<script type="text/plain" id="ing-eyes-notice">.*?</script>\n?'):
    s, k = re.subn(pat, "", s, flags=re.S)
    if k > 1:
        sys.exit("the picture reader: more than one block found")
if 'id="ing-eyes' in s or "ing-tail:ing-eyes" in s:
    sys.exit("the picture reader is still carried")
i = s.find("var BI=")
if i < 0:
    sys.exit("the list of carried apps was not found")
bi, end = json.JSONDecoder().raw_decode(s, i + len("var BI="))
if not isinstance(bi, dict) or s[end:end + 1] != ";":
    sys.exit("the list of carried apps was not where it should be")
s = s[:i] + "var BI={};" + s[end + 1:]
# a block still carried (Ingenium's own code names these ids in quotes, as text, and stays)
if re.search(r'<script\b[^>]*\sid="(ing-tail:)?ing-(builtin-[a-z0-9-]+|demo-cd|demo-forge)"', s) or not re.search(r'var ING_VERSION="[0-9.]+"', s):
    sys.exit("the lean page is not right")
open(dst, "w", encoding="utf-8").write(s)
print("lean Ingenium: %d bytes (left out %d carried blocks: %s; its list named %s)" % (
    len(s.encode("utf-8")), len(left), ", ".join(left), ", ".join(sorted(bi))))

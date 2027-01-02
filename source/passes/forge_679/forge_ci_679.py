"""The Forge 679 · every device's app and build made ready for Clavis and The Offline Project carried whole.

Each change is found exactly once or nothing is written.
  Windows (Forge-windows): quick_split.py knows Clavis's block; the app serves The Offline Project's folder on a fixed local address of
    its own (127.0.0.1:42094, which no other of the owner's apps uses, answering that address only) and gives it to the page
    (offline_project_url), since a page opened from the disk cannot run the Offline Project's rooms; the folder goes into the program
    (the_forge.spec; the installer takes the whole program folder); the build checks it first (check_op.py).
  The Mac (Forge-Mac, Mac project): the app already serves its folder on its own guarded address, so the page shows the Offline
    Project from there; the folder goes into the app (the_forge.spec, Build Mac App.command); the build checks it first.
  The Fire tablet (Forge-Fire): the app serves its assets on its own address and lets its pages go to one another; the build checks the
    folder in assets first.
  The iPhone and the iPad (The-forge-IOS): the app's server now follows the whole path under www (the Offline Project's rooms are in
    folders of their own), else the last name in www as before (the carried apps' parts sit flat there), refuses any path that climbs out, and names the kinds of file the Offline Project holds (fonts, webp,
    jpeg); the build checks the folder in www first.
usage: forge_ci_679.py FORGE_MAC FORGE_WINDOWS FORGE_FIRE FORGE_IOS"""
import os
import sys

if len(sys.argv) != 5:
    sys.exit(__doc__)
mac, win, fire, ios = sys.argv[1:5]
EDITS = {}


def edit(path, pairs):
    t = EDITS.get(path) or open(path, encoding="utf-8").read()
    for a, b in pairs:
        n = t.count(a)
        if n != 1:
            raise SystemExit("%s: expected once, found %d: %r" % (path, n, a[:100]))
        t = t.replace(a, b)
    EDITS[path] = t


# WINDOWS
edit(os.path.join(win, "quick_split.py"), [('IDS = ("forge-bi-ingenium", "forge-bi-cd", "forge-bi-self", "forge-bi-inkwell")',
                                            'IDS = ("forge-bi-ingenium", "forge-bi-cd", "forge-bi-self", "forge-bi-inkwell", "forge-bi-clavis")  # 679: Clavis')])
app_p = os.path.join(win, "the_forge_app.py")
app = open(app_p, encoding="utf-8").read()
SERVER = '''# ---------------------------------------------------------------------------
# 679 (2 January 2027): The Offline Project, carried whole. Her word, asked how The Forge should hold it: "Carry it whole". Its folder
# (the_offline_project) sits beside the page. The page opens from the disk, where the Offline Project's rooms cannot run, so the app
# serves that folder on a fixed local address of its own (127.0.0.1:42094, which no other of the owner's apps uses; fixed, so its Author
# Studio's versions are kept from one start to the next), answering that address only, and the page shows it in a full view of its own
# inside The Forge's window (never a second window: see CarpeApiSingle).
OP_PORT = 42094
_op_server = None
_op_lock = threading.Lock()


def _op_root():
    d = resource_path("the_offline_project")
    return d if os.path.isfile(os.path.join(d, "index.html")) else ""


def offline_project_url():
    """{'url': ...} once The Offline Project is served, or {'why': ...} in her words."""
    global _op_server
    root = _op_root()
    if not root:
        return {"why": "The Offline Project is not in this copy of The Forge."}
    with _op_lock:
        if _op_server is None:
            try:
                import functools
                import http.server
                import socketserver

                class _OPHandler(http.server.SimpleHTTPRequestHandler):
                    extensions_map = dict(http.server.SimpleHTTPRequestHandler.extensions_map, **{
                        ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
                        ".json": "application/json", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml", ".png": "image/png",
                        ".webp": "image/webp", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif", ".ico": "image/x-icon",
                        ".woff2": "font/woff2", ".woff": "font/woff", ".ttf": "font/ttf", ".otf": "font/otf", ".mp3": "audio/mpeg",
                        ".mp4": "video/mp4", ".webm": "video/webm", ".wasm": "application/wasm", ".txt": "text/plain; charset=utf-8"})

                    def log_message(self, *a):
                        pass

                    def end_headers(self):
                        self.send_header("Cache-Control", "no-store")
                        super().end_headers()

                    def _own(self):
                        host = (self.headers.get("Host") or "").strip().lower()
                        if host in ("127.0.0.1:%d" % OP_PORT, "localhost:%d" % OP_PORT):
                            return True
                        self.send_error(421, "This address answers only The Forge's own window.")
                        return False

                    def do_GET(self):
                        if self._own():
                            super().do_GET()

                    def do_HEAD(self):
                        if self._own():
                            super().do_HEAD()

                class _OPServer(http.server.ThreadingHTTPServer):
                    daemon_threads = True

                    def server_bind(self):
                        # its own address as its name: no lookup of the computer's network name, which can keep a
                        # server from answering while it waits (the Mac app's skip_server_name_lookup says why)
                        socketserver.TCPServer.server_bind(self)
                        self.server_name, self.server_port = self.server_address[0], self.server_address[1]

                    def handle_error(self, request, client_address):
                        pass   # a view that stops reading (closed, or opened anew) is no fault

                srv = _OPServer(("127.0.0.1", OP_PORT), functools.partial(_OPHandler, directory=root))
                threading.Thread(target=srv.serve_forever, name="offline-project", daemon=True).start()
                _op_server = srv
            except OSError:
                # the address is taken: by this app's own server from a start before, or by another program
                try:
                    import urllib.request
                    with urllib.request.urlopen("http://127.0.0.1:%d/op_files.json" % OP_PORT, timeout=3) as r:
                        if b"forge-offline-project" not in r.read():   # the whole list (small), so nothing is cut off
                            raise OSError("another program")
                except Exception:
                    log_problem("offline_project_url: 127.0.0.1:%d is taken" % OP_PORT)
                    return {"why": "The Offline Project's address on this computer (127.0.0.1:%d) is taken by another program." % OP_PORT}
            except Exception:
                log_problem("offline_project_url", sys.exc_info())
                return {"why": "The Offline Project could not be opened."}
    return {"url": "http://127.0.0.1:%d/index.html?from=forge" % OP_PORT}


'''
if app.count("class CarpeApiSingle:\n") != 1 or app.count("class CarpeApi:\n") != 1:
    raise SystemExit("the Windows app: its two API classes were not found once")
app = app.replace("class CarpeApiSingle:\n", SERVER + "class CarpeApiSingle:\n", 1)
i = app.index("class CarpeApi:\n") + len("class CarpeApi:\n")
j = min(x for x in (app.find("\ndef ", i), app.find("\nclass ", i), app.find("\n# ----", i)) if x >= 0)
k644 = app.find("\n# 644 (forge_guard_644.py)", i)
if 0 <= k644 < j:
    j = k644   # above the 644 comment, which belongs to the function after it
app = app[:j] + ("\n\n# 679: both API classes give the page The Offline Project's own address\n"
                 "def _api_offline_project_url(self):\n    return offline_project_url()\n\n\n"
                 "CarpeApiSingle.offline_project_url = _api_offline_project_url\nCarpeApi.offline_project_url = _api_offline_project_url\n") + app[j:]
EDITS[app_p] = app
edit(os.path.join(win, "the_forge.spec"), [("          + [('the_forge.ico', '.'), ('the_forge.png', '.')] + extra_datas,",
                                            "          + [('the_forge.ico', '.'), ('the_forge.png', '.')] + extra_datas\n"
                                            "          + ([('the_offline_project', 'the_offline_project')] if os.path.isdir(os.path.join(SPECPATH, 'the_offline_project')) else []),  # 679")])
edit(os.path.join(win, ".github", "workflows", "main.yml"), [(
    '          if ($LASTEXITCODE -ne 0) { Write-Error "The quick page could not be made from the_forge.html."; exit 1 }\n          exit 0\n',
    '          if ($LASTEXITCODE -ne 0) { Write-Error "The quick page could not be made from the_forge.html."; exit 1 }\n'
    '          # 679: The Offline Project, carried whole beside the page, every file checked by its length and fingerprint, with its\n'
    '          # Author Studio (her word: "Carry it whole")\n'
    '          python check_op.py the_offline_project\n'
    '          if ($LASTEXITCODE -ne 0) { Write-Error "The Offline Project beside the page is not whole."; exit 1 }\n'
    '          exit 0\n')])

# THE MAC
edit(os.path.join(mac, "Mac project", "the_forge.spec"), [(
    "    datas=extra_datas + ([('the_forge_parts', 'the_forge_parts')] if os.path.isdir('the_forge_parts') else []) + [('the_forge.html', '.'), ('the_forge.icns', '.'), ('the_forge.png', '.')],",
    "    datas=extra_datas + ([('the_forge_parts', 'the_forge_parts')] if os.path.isdir('the_forge_parts') else [])\n"
    "          + ([('the_offline_project', 'the_offline_project')] if os.path.isdir('the_offline_project') else [])  # 679: The Offline Project, whole\n"
    "          + [('the_forge.html', '.'), ('the_forge.icns', '.'), ('the_forge.png', '.')],")])
edit(os.path.join(mac, "Mac project", "Build Mac App.command"), [(
    '  # 678: the apps the Forge carries, kept beside the page\n  cp -R "the_forge_parts" "$WORK/" 2>>"$LOG"\n',
    '  # 678: the apps the Forge carries, kept beside the page\n  cp -R "the_forge_parts" "$WORK/" 2>>"$LOG"\n'
    '  # 679: The Offline Project, carried whole, and its check\n  cp -R "the_offline_project" "$WORK/" 2>>"$LOG"\n  cp "check_op.py" "$WORK/" 2>>"$LOG"\n')])
edit(os.path.join(mac, ".github", "workflows", "main.yml"), [(
    '          "$VPY" forge_parts.py check the_forge.html the_forge_parts\n',
    '          "$VPY" forge_parts.py check the_forge.html the_forge_parts\n'
    '          # 679: The Offline Project, carried whole beside the page (her word: "Carry it whole"), every file checked\n'
    '          "$VPY" check_op.py the_offline_project\n')])

# THE FIRE TABLET
edit(os.path.join(fire, ".github", "workflows", "main.yml"), [(
    '          python3 forge_parts.py check app/src/main/assets/the_forge.html app/src/main/assets/the_forge_parts\n',
    '          python3 forge_parts.py check app/src/main/assets/the_forge.html app/src/main/assets/the_forge_parts\n'
    '          # 679: The Offline Project, carried whole in assets (her word: "Carry it whole"), every file checked\n'
    '          python3 check_op.py app/src/main/assets/the_offline_project\n')])

# THE IPHONE AND THE IPAD
OLD_PATH = ('        let last = url.path.split(separator: "/").last.map(String.init) ?? "the_forge.html"\n'
            '        let base = (last as NSString).deletingPathExtension\n'
            '        let ext  = (last as NSString).pathExtension\n'
            '        guard let fileURL = Bundle.main.url(forResource: base, withExtension: ext, subdirectory: "www"),\n')
NEW_PATH = ('        // 679: the whole path under www, not its last name alone (The Offline Project keeps its rooms in folders of its own);\n'
            '        // a path that climbs out of www is refused\n'
            '        let parts = url.path.split(separator: "/").map(String.init).filter { !$0.isEmpty }\n'
            '        if parts.contains("..") || parts.contains(".") {\n'
            '            urlSchemeTask.didFailWithError(URLError(.fileDoesNotExist))\n'
            '            return\n'
            '        }\n'
            '        let last = parts.last ?? "the_forge.html"\n'
            '        let base = (last as NSString).deletingPathExtension\n'
            '        let ext  = (last as NSString).pathExtension\n'
            '        let dir  = (["www"] + parts.dropLast()).joined(separator: "/")\n'
            '        // first the whole path; else the last name in www itself, as before 679 (the apps The Forge carries sit flat in www,\n'
            '        // beside the quick page, which asks for them under the_forge_parts/)\n'
            '        guard let fileURL = Bundle.main.url(forResource: base, withExtension: ext, subdirectory: dir)\n'
            '                         ?? Bundle.main.url(forResource: base, withExtension: ext, subdirectory: "www"),\n')
OLD_MIME = '        case "ico":         return "image/x-icon"\n        default:            return "application/octet-stream"\n'
NEW_MIME = ('        case "ico":         return "image/x-icon"\n'
            '        case "webp":        return "image/webp"\n'
            '        case "jpg", "jpeg": return "image/jpeg"\n'
            '        case "gif":         return "image/gif"\n'
            '        case "woff2":       return "font/woff2"\n'
            '        case "woff":        return "font/woff"\n'
            '        case "ttf":         return "font/ttf"\n'
            '        case "otf":         return "font/otf"\n'
            '        case "mp3":         return "audio/mpeg"\n'
            '        case "mp4":         return "video/mp4"\n'
            '        case "webm":        return "video/webm"\n'
            '        case "wasm":        return "application/wasm"\n'
            '        case "txt":         return "text/plain"\n'
            '        default:            return "application/octet-stream"\n')
for rel in ("ShellSchemeHandler.swift", os.path.join("iphone-ipad", "TheForge", "ShellSchemeHandler.swift")):
    edit(os.path.join(ios, rel), [(OLD_PATH, NEW_PATH), (OLD_MIME, NEW_MIME)])
edit(os.path.join(ios, ".github", "workflows", "main.yml"), [(
    '          python3 forge_parts.py check TheForge/www/the_forge.html TheForge/www\n',
    '          python3 forge_parts.py check TheForge/www/the_forge.html TheForge/www\n'
    '          # 679: The Offline Project, carried whole in www (her word: "Carry it whole"), every file checked\n'
    '          python3 check_op.py TheForge/www/the_offline_project\n')])

for p, t in EDITS.items():
    open(p, "w", encoding="utf-8").write(t)
print("forge_ci_679: %d files made ready" % len(EDITS))
for p in sorted(EDITS):
    print("  " + p)

"""The Forge 678 · each device's build makes what its app needs from the quick page and its parts (forge_parts.py).
usage: forge_ci_678.py FORGE_WINDOWS FORGE_IOS FORGE_MAC FORGE_FIRE
Each argument is a copy of that repository. From 678 every repository keeps the quick page with the apps The Forge carries beside it
in parts, a part longer than 90 MB in pieces, and parts.json (forge_repo_678.py writes them). This adds to each build the step that
makes them ready, every piece checked by its length and fingerprint before it is used, and a check of the finished app:

  Windows         the full page is made again from the parts (join) before quick_split.py makes the program's own parts from it;
                  the project zip leaves the parts out (it holds the full page); Git keeps the parts byte for byte
  Mac             each part made whole (whole) before PyInstaller; the opened app must serve each part whole beside its page;
                  Build Mac App.command does the same, and takes the parts with it when it builds on the Mac's own disk
  iPhone and iPad each part made whole in www (whole) before Xcode; the app inside the IPA must hold each part whole
  Fire            each part made whole in the assets (whole) before Gradle; the APK must hold each part whole

Each change is found once, or the script stops; it may run again. It reads nothing of another app."""
import os
import sys

if len(sys.argv) != 5:
    sys.exit(__doc__)
win, ios, mac, fire = sys.argv[1:5]


def edit(path, pairs):
    s = open(path, encoding="utf-8").read()
    for a, b in pairs:
        if b in s:
            continue  # written by an earlier run of this script (several new texts begin with the old one)
        if s.count(a) != 1:
            raise SystemExit("%s: %r not found once" % (path, a[:70]))
        s = s.replace(a, b)
    open(path, "w", encoding="utf-8", newline="").write(s)


# Windows
edit(os.path.join(win, ".github", "workflows", "main.yml"), [
    ("""          Set-Location $env:PROJ
          if (Test-Path quick) { Remove-Item quick -Recurse -Force }
          python quick_split.py split the_forge.html quick
""", """          Set-Location $env:PROJ
          # 678: the repository keeps the quick page with the apps beside it in parts (the_forge_parts, forge_parts.py), as GitHub
          # keeps no file over 100 MiB; the full page is made from them first, every piece checked by its length and fingerprint,
          # and the steps below read it as before
          python forge_parts.py join the_forge.html the_forge_parts the_forge.html
          if ($LASTEXITCODE -ne 0) { Write-Error "The full page could not be made from the quick page and its parts."; exit 1 }
          if (Test-Path quick) { Remove-Item quick -Recurse -Force }
          python quick_split.py split the_forge.html quick
"""),
    ("""Where-Object { $_.Name -notin @('.git', 'dist', 'build', '__pycache__', 'quick') }""",
     """Where-Object { $_.Name -notin @('.git', 'dist', 'build', '__pycache__', 'quick', 'the_forge_parts') }"""),
])
edit(os.path.join(win, ".gitattributes"), [
    ("""# The installer script is kept as committed.
*.iss -text
""", """# The installer script is kept as committed.
*.iss -text
# 678: the apps the Forge carries, kept beside the page in parts, byte for byte
the_forge_parts/** -text
"""),
])

# the Mac
edit(os.path.join(mac, ".github", "workflows", "main.yml"), [
    ("""          cd "$PROJ"
          set -o pipefail
          "$VPY" -m PyInstaller --noconfirm --clean the_forge.spec 2>&1 | tee "$RUNNER_TEMP/build-log.txt"
""", """          cd "$PROJ"
          set -o pipefail
          # 678: each app the Forge carries is kept beside the page in the_forge_parts, in pieces where long (forge_parts.py);
          # each is made whole there, every piece checked by its length and fingerprint, and the app serves the folder
          "$VPY" forge_parts.py whole the_forge_parts
          "$VPY" forge_parts.py check the_forge.html the_forge_parts
          "$VPY" -m PyInstaller --noconfirm --clean the_forge.spec 2>&1 | tee "$RUNNER_TEMP/build-log.txt"
"""),
    ("""            case "$HDR" in *no-store*) ;; *) echo "$MODE: the page is not marked no-store, so a new build could show an old page"; exit 1;; esac
""", """            case "$HDR" in *no-store*) ;; *) echo "$MODE: the page is not marked no-store, so a new build could show an old page"; exit 1;; esac
            # 678: each app the Forge carries must be served beside the page, whole, at the length parts.json names
            for ID in forge-bi-ingenium forge-bi-cd forge-bi-self forge-bi-inkwell; do
              GOT=$(curl -s -o /dev/null -w '%{size_download}' --max-time 120 "http://127.0.0.1:42001/the_forge_parts/$ID.txt" || true)
              WANT=$("$VPY" -c "import json,sys; print([p['size'] for p in json.load(open('the_forge_parts/parts.json'))['parts'] if p['id']==sys.argv[1]][0])" "$ID")
              echo "$MODE: $ID served beside the page: $GOT bytes of $WANT"
              if [ "$GOT" != "$WANT" ]; then echo "$MODE: $ID is not served whole beside the page"; exit 1; fi
            done
"""),
])
edit(os.path.join(mac, "Mac project", "Build Mac App.command"), [
    ("""  cp "the_forge_app.py" "the_forge.spec" "the_forge.icns" "the_forge.png" "the_forge.html" "$WORK/"
  cp "BUILD_INFO.txt" "$WORK/" 2>/dev/null || true 2>>"$LOG"
  cd "$WORK" || exit 1
  for f in "the_forge_app.py" "the_forge.spec" "the_forge.icns" "the_forge.png" "the_forge.html"; do
""", """  cp "the_forge_app.py" "the_forge.spec" "the_forge.icns" "the_forge.png" "the_forge.html" "forge_parts.py" "$WORK/"
  cp "BUILD_INFO.txt" "$WORK/" 2>/dev/null || true 2>>"$LOG"
  # 678: the apps the Forge carries, kept beside the page
  cp -R "the_forge_parts" "$WORK/" 2>>"$LOG"
  cd "$WORK" || exit 1
  for f in "the_forge_app.py" "the_forge.spec" "the_forge.icns" "the_forge.png" "the_forge.html" "forge_parts.py" "the_forge_parts/parts.json"; do
"""),
    ("""rm -rf build dist
say "Building. This takes a few minutes and the window will look idle..."
""", """# 678: each app the Forge carries is kept beside the page in the_forge_parts, in pieces where long; each is made whole there,
# every piece checked by its length and fingerprint (forge_parts.py), before the app is built
if ! "$PY" forge_parts.py whole the_forge_parts >>"$LOG" 2>&1; then
  say "The apps the Forge carries (the folder the_forge_parts) are missing or not as parts.json names them. See $LOG"
  read -r -p "Press Return to close. "; exit 1
fi
rm -rf build dist
say "Building. This takes a few minutes and the window will look idle..."
"""),
])

# iPhone and iPad
edit(os.path.join(ios, ".github", "workflows", "main.yml"), [
    ("""          test -f "TheForge/www/the_forge.html" || { echo "::error::$APP_FOLDER/TheForge/www/the_forge.html is missing. Upload the folder $APP_FOLDER again."; exit 1; }
""", """          test -f "TheForge/www/the_forge.html" || { echo "::error::$APP_FOLDER/TheForge/www/the_forge.html is missing. Upload the folder $APP_FOLDER again."; exit 1; }
          # 678: the apps the Forge carries are beside the page in www, in pieces where long (forge_parts.py); each is made whole
          # there, every piece checked by its length and fingerprint, and the app serves them from its bundle
          python3 forge_parts.py whole TheForge/www
          python3 forge_parts.py check TheForge/www/the_forge.html TheForge/www
"""),
    ("""          cmp -s "$APP/www/the_forge.html" "TheForge/www/the_forge.html" || { echo "::error::The app inside the IPA is not the file the_forge.html that was uploaded."; exit 1; }
""", """          cmp -s "$APP/www/the_forge.html" "TheForge/www/the_forge.html" || { echo "::error::The app inside the IPA is not the file the_forge.html that was uploaded."; exit 1; }
          python3 forge_parts.py check "$APP/www/the_forge.html" "$APP/www" || { echo "::error::The apps the Forge carries are not whole beside the page inside the app."; exit 1; }
"""),
])

# Fire
edit(os.path.join(fire, ".github", "workflows", "main.yml"), [
    ("""          cd "$PROJ"
          set -o pipefail
          gradle --no-daemon :app:assembleRelease 2>&1 | tee "$RUNNER_TEMP/build-log.txt"
""", """          cd "$PROJ"
          set -o pipefail
          # 678: the apps the Forge carries are beside the page in assets/the_forge_parts, in pieces where long (forge_parts.py);
          # each is made whole there, every piece checked by its length and fingerprint, and the app serves them from its assets
          python3 forge_parts.py whole app/src/main/assets/the_forge_parts
          python3 forge_parts.py check app/src/main/assets/the_forge.html app/src/main/assets/the_forge_parts
          gradle --no-daemon :app:assembleRelease 2>&1 | tee "$RUNNER_TEMP/build-log.txt"
"""),
    ("""          ls -la "$GITHUB_WORKSPACE/the-forge.apk"
""", """          ls -la "$GITHUB_WORKSPACE/the-forge.apk"
          # 678: the APK must hold the page and, beside it, each app the Forge carries whole, as parts.json names them
          python3 - "$GITHUB_WORKSPACE/the-forge.apk" app/src/main/assets/the_forge_parts/parts.json <<'PY'
          import hashlib, json, sys, zipfile
          z = zipfile.ZipFile(sys.argv[1]); lst = json.load(open(sys.argv[2])); names = set(z.namelist()); bad = []
          for p in lst["parts"]:
              n = "assets/the_forge_parts/%s.txt" % p["id"]
              if n in names and hashlib.sha256(z.read(n)).hexdigest() == p["sha256"]:
                  print("the APK holds %s whole: %d bytes" % (p["id"], p["size"]))
              else:
                  bad.append(p["id"])
          if "assets/the_forge.html" not in names or hashlib.sha256(z.read("assets/the_forge.html")).hexdigest() != lst["quick"]["sha256"]:
              bad.append("the_forge.html")
          if bad:
              print("::error::the APK does not hold these as parts.json names them: " + ", ".join(bad)); sys.exit(1)
          PY
"""),
])
print("The Forge 678's device builds: Windows joins, the Mac, iPhone and iPad, and Fire make each part whole, and each checks its app")

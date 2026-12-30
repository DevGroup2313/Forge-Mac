# The Forge's editions

Every build of The Forge is made into every edition below, in the same session (the working rule "Every edition follows every build", CLAUDE.md). The release that makes a build writes each row's new build here. A row marked behind or waiting is not done.

| Edition | Where it lives | Devices | Build | Made by | Checked by |
| --- | --- | --- | --- | --- | --- |
| The Forge | `the_forge.html` in Forge-Mac, Forge-windows, Forge-Fire and The-forge-IOS, and each one's Releases | Mac, Windows, Fire, iPhone and iPad | 675 | its pass, then each repository's build | its tests |
| Its demonstration | carried by Ingenium (`source/build/apps/demos/forge_demo.json.gz`) and by The Offline Project (`apps/the-forge*.js`) | (inside those apps) | 674, behind by one | Ingenium's `offline_project/forge_demo/forge_demo_6NN.py` | Ingenium's `make_demos.py` |

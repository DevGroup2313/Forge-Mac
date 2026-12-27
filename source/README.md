# How The Forge is built (since 27 December 2026)

THE FORGE  |  Copyright (c) 2026 Yannie D. Forest. All rights reserved. NO LICENCE IS GRANTED. See LICENCE.txt.

The owner's rule of 27 December 2026: "I want my apps to not have any dependencies on any other apps, not even the ones that I make.
Everything should always be optional and the apps be self sustained." So The Forge is built from its own repositories alone, and
this folder holds everything that makes it. Until that day its scripts were kept in other apps' repositories: passes 631 to 656 in
Ingenium's (Ingenium-Mac-Mini, `source/offline_project`), passes 658 to 671 in Carpe Diem's (Carpe-Diem-Gift, `source`). They moved
here whole, with The Forge's own copy of every piece they share with those apps.

## The page is The Forge's source

`the_forge.html`, as released in The Forge's four repositories, is The Forge. A change is a pass on it: a script that reads the page
as released and writes the next one (`passes/forge_NNN/forgeNNN.py`), then a script that writes it into the four repositories
(`forge_repo_NNN.py`). A new pass reads The Forge's own page and this folder, and nothing of another app.

## What is here

- `passes/forge_631` to `passes/forge_671`: each pass as it was run, with its notes and tests. Passes 657, 661 and 670 have no
  folder: none was kept in the repositories this move came from (670 is the doors' work in progress, kept with Carpe Diem's door
  work in another session).
- The Forge's own copies of what the passes share with Carpe Diem: `passes/forge_fit.py`, `mac_start_check.py`, `no_build_dates.py`,
  `shared_swap.py` with the earlier texts it swaps (`shared_prev_61` to `64`), the Quiet Screen (`passes/quiet_screen_v3`), the doors
  (`passes/door_v3`) and the waterfalls' credits (`passes/qs_credit.py`).
- The Forge's own copies of two helpers from Ingenium: `security/fingerprint.py` (the fingerprints in BUILD_INFO.txt) and
  `security/permits.py` (the permit block, with The Forge's own licence text, `licence/LICENCE_forge.txt`).
- `record_until_656.md`: the notes that were kept with passes 631 to 656, whole, as a record.

## Running an old pass again

The old passes are a record, not a build: The Forge is never built by running them again. They were run in temporary folders, and
several name paths of that time: other apps' repositories (Ingenium's Quiet Screen places, its helpers, Carpe Diem's 1116 folder).
Reading another app is only ever an optional step, to bring in a newer copy of a piece that app has (a newer Quiet Screen, or a newer
copy of an app The Forge carries). It is never needed to build The Forge.

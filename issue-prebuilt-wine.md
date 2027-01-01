Split out from "Later" in #222. It waits for #50: first the fork win4wine/wine has to replace the patch files here.

Building our Wine took 19 minutes in CI. Once the fork is in use, CI here could download a Wine that was built there. Until then, the cache of #224 does most of this.

## What it needs

- **An exact version.** This repository names a commit and a checksum, as `wine/upstream.env` does for the source today, and not "the latest". Otherwise a check here could break without any change here.
- **Builds from the fork**, made on the same Debian 13 as now. When I looked on 1 January, it had no CI and no releases yet.
- **A test before the merge there.** A change of Wine should run a win4wine session first. Otherwise a mistake shows only when this repository moves to the new build.
- **A fallback.** CI still builds from source when a commit has no published build.

In #50, chrisnew suggested that each project builds its own Wine in its own releases, with no separate releases in win4wine/wine. So we should agree first on where CI's builds would live.

---
I used AI (Claude) to draft this text.

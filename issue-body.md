People keep finding shell bugs by using win4wine that CI could have found first. I looked at what the tests cover today, and tried a ReactOS session in a container. I suggest running more of the existing tests in CI, in three steps. The PRs are open as drafts: #223, #224 and #225.

## What there is (at 4046453f)

| Layer | Tests | In CI? |
|---|---|---|
| A whole session | a few scripts, such as `reactos_session.py`, `bridge_integration.py` and `recovery_integration.py` | no |
| Probes of the Windows API, in Wine | 242 C programs; 106 mention `PASS`, and most of the others print values to compare with Windows by eye | no |
| One program, with stand-ins for the rest | most of the 69 Python scripts | no |
| Units | 150 Go tests of `w4w` | **yes** |

CI also checks that `w4w`, the bridge, Wine and the Nix packages build. It never starts a shell.

**Coverage**

| | In CI | With the tests that need neither Wine nor a Windows medium | And one ReactOS session |
|---|---|---|---|
| `w4w` (Go, statements) | 28.5% | 28.8% | 32.8% |
| The native programs in C (lines) | 0% | about 52% | about 60% |

- `w4w` varies by package: 82% of `shared`, but about 10% of `win7` and `win2k`.
- The C figure covers `bridge-wm/`, `session/` and `greeter/`. Most of what is missing there is the logon screens of XP, 2000 and 7, which need their files.
- Not measured: the Win32 programs (`proxy.c`, `xp-explorer/helpers/`), the Wine patches and labwc.

## Would this have found recent bugs?

Some. Between 25 December and 1 January I count about 74 fixes of behavior that came without an automated test. Going mostly by their titles:

- **About 33 could show in a ReactOS session**, 9 of them only on Wayland. Examples: the taskbar button of a killed program stayed (712c51e0), Win+D did not bring the windows back (0b99454b), the dead "/" item in the Folders tree (568f8439).
- **About 41 need the shell or the programs of XP, 2000 or 7.** Their files cannot be in CI, so these still need people with their own media.

## Suggestion

1. **#223: run the tests that need neither Wine nor a Windows medium on every PR.** It is about 45 scripts and takes a few minutes. Compile the probes too.
2. **#224: run a ReactOS session on every PR.** It downloads ReactOS's official release, as `setup.sh --shell reactos` does, and uses the shell as a person would: Start menu, folders, a file of an unknown type, Show Desktop, log off. On my machine, a session from an empty home folder to the log off took 77 seconds with Wine already built.
3. **#225: run the probes that print PASS or FAIL in that session.** They test the Wine patches, which nothing in CI does now.

After that, a fix could come with a test where one is possible. Later steps could be a Wayland session, and pictures to compare.

## Why the PRs are split by Wine

Wine decides how long a check takes. Building it took about 19 minutes on GitHub, and most tests do not need it.

- **#223 needs no Wine.** It answers in about 10 minutes, and a broken Wine build cannot hide its result.
- **#224 and #225 need Wine.** They build it from `wine/` and cache it, so mainly PRs that change `wine/` wait for a build.
- **Some tests that need Wine are in none of the three yet.** `wine_restore.py`, `workarea.py`, `native_frames.py`, `xterm_redraw.py`, `wm_latency.py` and `file_acl.py` may work in the ReactOS session, but I have not tried. I would rather start small and add them later. `wayland_compositor.py` needs no Wine, but it needs the patched labwc.

## Later: Wine from win4wine/wine

Once [win4wine/wine](https://github.com/win4wine/wine) replaces the patch files (#50), this CI would not have to build Wine at all. The fork could publish a build of each commit, and CI here could download it. I suggest:

- **Pin the commit**, as `wine/upstream.env` does now, and download the build of exactly that commit. With "the latest build", a check here could break without any change here.
- **Run the ReactOS session and the probes in the fork's CI too.** Otherwise a Wine change that breaks a shell is only noticed when the commit here is updated.
- **Keep building from source as the fallback**, for a commit that has no published build.

Until then, the cache in #224 does this job, and only that part of the workflow would change.

## Later: tests that need Windows

They cannot run in CI, but they can be in this repository and run the same way for everyone. Today each script takes its own arguments (mostly the folder that `w4w extract` makes), and no command runs them all. I imagine one command that each maintainer points at what they already have:

- **An ISO:** make the XP, 2000 or 7 session from it, and run that shell's tests and probes there. `docker/desktop.sh` already makes such a session from an ISO.
- **A Windows installation, such as a virtual machine:** run the same probes on real Windows, and compare the results with Wine's.

It would print a short summary of what passed, to paste into the PR under "Tested". Windows files would stay on the maintainer's computer.

## Found on the way

- `tests/build.sh` stops at `menu-owner-draw.c`, whose warnings are errors, so the probes after it are not built. #223 fixes this.
- In the ReactOS session, Esc does not close the Start menu that the Windows key opened.
- Win+D twice brings My Computer and an "Open With" dialog back in swapped order.

I saw the last two on v0.22.0 as well. I have not compared them with a real ReactOS, so they may not be win4wine's.

---
I used AI (Claude) to run and measure the tests, sort the fixes and draft this text.

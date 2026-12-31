# Review walkthrough: `w4w` on Go's standard library

This describes commit `145ea30`, after the rebase on `master` of 30 December. It was written by Claude, who also wrote the change, so use it as a map and not as an independent review.

## In short

- `w4w` was ported from Python and carried its own copies of Python's `argparse`, `json`, `pathlib`, `shutil`, `os.walk`, ElementTree, `int()` and `str`. Those copies are gone.
- The commands now call Go's `flag`, `encoding/json`, `encoding/xml` and `path/filepath`, through five small packages.
- What `w4w` extracts, installs and writes to the registry is meant to stay the same.

## Where the lines are

| Part | Added | Removed | How to read it |
|---|---:|---:|---|
| Eight deleted packages | 0 | 2,478 | Skip. The compiler shows that nothing uses them |
| Five new packages | 465 | 0 | **Read in full** (step 1) |
| Tests of the new packages | 74 | 0 | Skim |
| 60 edited Go files | 2,012 | 3,773 | About half are plain renames (step 2) |
| `w4w/README.md` | 51 | 163 | **Read "Keep the behavior"** (step 5) |
| **Total** | **2,602** | **6,414** | |

With the renames below applied to both versions, the edited files add about 1,040 lines instead of 2,012. So there are roughly 1,500 lines of new logic to read, and many of them are command options.

## Step 1: read the new packages (465 lines)

| Package | Lines | Replaces | Look at |
|---|---:|---|---|
| [`cli`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/cli/cli.go) | 78 | `argparse` (728) | [`Parse`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/cli/cli.go#L52): `flag` stops at the first argument that is not an option, so the loop goes on after it. `--` ends the options |
| [`jsonfile`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/jsonfile/jsonfile.go) | 75 | `pyjson` (662) | [`StringOr`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/jsonfile/jsonfile.go#L70): `null` counts as missing. Keys are written in alphabetical order |
| [`files`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/files/files.go) | 174 | `pyshutil`, `pypath`, `pywalk` (492) | [`Find`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/files/files.go#L141), [`Resolve`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/files/files.go#L159) and [`CopyAttributes`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/files/files.go#L63) |
| [`number`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/number/number.go) | 43 | `pyint` (139) | [`Parse`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/number/number.go#L13): a 64-bit value with the top bit set becomes negative, with the same bits |
| [`xmltree`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/xmltree/xmltree.go) | 95 | `etree` (228) | [`Parse`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/xmltree/xmltree.go#L75): UTF-16, and line breaks inside attributes |

`pystr` (216) has no package of its own. Its callers use `strings`, plus [`textenc.Lines`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/textenc/textenc.go#L396), which also ends a line at a form feed and at Unicode's separators.

## Step 2: know the renames, then skim past them

| Before | After |
|---|---|
| `pypath.Join`, `Name`, `Suffix`, `Parent` | `filepath.Join`, `Base`, `Ext`, `Dir` |
| `shellprefix.IsFile`, `pyshutil.Exists`, ... | `files.IsFile`, `files.Exists`, ... |
| `shellprefix.CopyFile`, `pyshutil.Copy2` | `files.Copy`, `files.Clone` |
| `shellprefix.IterDir`, `Glob`, `SortPaths` | `files.List`, `Glob`, `Sort` |
| `pystr.Lower`, `Strip`, `StripChars`, `SplitLines` | `strings.ToLower`, `TrimSpace`, `Trim`, `textenc.Lines` |
| `pyint.Must`, `pyint.Parse` | `number.Must`, `number.Parse` |
| `*pyjson.Object` | `jsonfile.Object` (a map) |
| `KeyError: ...` in a panic | `unknown: ...` |

Two points about them:

- `strings.ToLower` and `TrimSpace` treat a few rare Unicode characters differently from Python. They are used on file names, INF text and registry text.
- `files.List` is sorted, where `IterDir` kept the disk's order. So `files.Find`, which ignores case, may pick another file when two names differ only in case.

These files are only renames: `win2kdefaults`, `hive`, `media`, `shared`, `winehold`, `win2k/filetypes.go`, `win2k/regqueue.go`, `shellprefix/update.go` and `shellprefix/folders.go`.

## Step 3: read the parts that were rewritten

In this order, the ones with the most to get wrong first.

1. **[`samefile`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/samefile/samefile.go)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-c346885c526df9af707768e3cc49f38114230f4bb2f5f78a0393173f61a85437)) decides at each login whether a staged file must be copied again. The store is now a typed map. An old `.staged.json` fails to load and [counts as empty](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/samefile/samefile.go#L103), so the first `stage` compares every file. Check that [`Check`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/samefile/samefile.go#L164) returns true early only when all stamps of both files are equal.
2. **[`daclbackup`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/daclbackup/daclbackup.go)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-539d760a3b5db0ec60ea9c2724f67dea935747a12ef68a0bbb7455c68d3785f1)) saves and restores access lists. A path that is not UTF-8 now goes in a `path_hex` field. An old backup's entry for such a path is reported as not restored.
3. **[`sharerights`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/sharerights/sharerights.go)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-a7522dfa1838032eea57a27ce9d9845818569b85d7a281b7554c7518eaa3b8f3)) can change file permissions with `--fix`. The walk uses `filepath.WalkDir`. Check that it stays on one file system and does not follow links.
4. **[`extractwin7`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/extractwin7/extractwin7.go#L424)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-1eb0a2b0cc29d2f1e056c002a834850da420b27a907dee467ae255d68dc1230b)) picks the newest version of each component. `version` and `sortByVersion` are new.
5. **[`win2k/assets.go`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/win2k/assets.go#L41)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-89498fe292eaa00a001c44dc38276ffd6f95ed4ded08ba71b796361bb65e06fa)) checks the paths of the inventory. Check that a path [cannot leave the prefix](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/win2k/assets.go#L193).
6. **[`manifests`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/manifests/manifests.go#L76)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-e40f03b9df08502a5240852d33eda7c05e4af55e27fb45f94345fa25b0beb0f1)) turns manifest values into registry lines. `Number` and `ValueLine` matter most.
7. **[`exit`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/exit/exit.go)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-bb89f7713492e70a9d4025b57d9e304f471cca078f5486bab21712bac5178660)) turns a panic into one line on stderr and status 1.
8. **[`win7/parts.go`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/win7/parts.go)** ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-aad3c201c350452b1d10c1b1316e3f59f42f5d9478f62689b56b8052b480d2d9)) has the largest diff. Most of it is removed JSON helpers. Read the application shortcuts.

One small difference remains: `extras` copies our own helper programs with `files.Clone`, so the copies also keep the times and extended attributes of the originals. Before, only the contents and the mode were copied.

The second commit answers mikuta0407's review: [`themeFiles`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/win7/parts.go#L870) asks again whether two folders are the same folder, and [`retire`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/win2k/profile.go#L409) keeps a file that cannot be read. Each has a test.

## Step 4: spot-check one command's options

All the `Main` functions with options changed in the same way. [`migrate`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/migrate/migrate.go) ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-58674522ee286f9b9fb0bea7b78b50bbbbcb52b5757c94b731825e9e9c66074e)) is a short example, and [`extract`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/extract/extract.go) ([diff](https://github.com/win4wine/win4wine/pull/146/files#diff-4052b1b31f82ef1b140f1091d7bdddcfb0298cacde4078f65f77788124ffae3a)) the one with a repeatable option. Before, `argparse` accepted `--lan` for `--lang`; `flag` does not.

## Step 5: read the changed rule

In [`w4w/README.md`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/README.md?plain=1#L43), "Keep the behavior" no longer covers the wording of messages or the layout of JSON files. mikuta0407 [agreed to this](https://github.com/win4wine/win4wine/pull/146#issuecomment-8228111591), as long as the repository's scripts can still read what they use.

The outputs that the scripts read are `extract --missing`, `media`, `extract-version`, `patch-state --digest`, `json-get`, and `extract_version` in `media.json`. [`Digest`](https://github.com/win4wine/win4wine/blob/145ea3038dd1c0ad02a5364bf1316b2f89f75ce8/w4w/internal/patchstate/patchstate.go#L192) deserves a look: a different digest would make `setup.sh` build Wine again.

## What was checked

| Check | Result |
|---|---|
| `go test ./...` on amd64 and 386 | Passed |
| `go vet` on amd64, 386 and arm64 | Passed |
| CI on this pull request | See the Checks tab |
| Real XP, 2000 and 7 ISOs and ReactOS in a VM, X11, by mikuta0407, before the rebase | Same files, prefixes and registry apart from times and random IDs. All four shells start and work |
| Old and new binary side by side: four extractions, four kinds of prefix, `migrate`, `display`, `pins`, `extras`, small commands | Same files, modes, attributes, Wine calls and exit statuses, apart from the changes listed in the description |
| Outputs that the scripts read, `master` against this branch | Same for the kinds of values that the scripts read |

The side-by-side runs used a stand-in for Wine that records each call. ReactOS was the real 0.4.16; the XP, 2000 and 7 media were made up. All of it was run again after the rebase.

**Not checked:** a Wayland session, or running on ARM64.

## Questions to answer before approving

- [ ] Do the five new packages do what their comments say?
- [ ] Is one slower `stage` after the update acceptable?
- [ ] Is it fine that `--lan` no longer works for `--lang`?

<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

## What and why / 内容と理由

Part of #222. Nothing changes for users. A new C program can't be added without a test unnoticed: CI now fails for a C file that no `tests/*.py` runs or builds, unless it is in a list of known gaps.

- **The check** is a Go test, `w4w/internal/ctests`, next to the one that checks `wine/patches`. It reads which C files each program has from `bridge-wm/build.sh`, and which programs the tests name.
- **The list** has the 32 of 102 C files that have no such test today. A file that gets a test, or is deleted, has to leave the list, so the list stays correct.
- `go test` in CI runs with `-count=1`, because Go's cache does not see changes outside `w4w/`. #182 makes the same change.
- `tests/idle_watch.py` now names the program that `bridge-wm/build.sh` builds.

It only reads text. It can't tell how much of a file a test covers, and a test that needs Windows files counts although CI doesn't run it.

It doesn't depend on #223, #224 or #225, and passes when merged with each of #182, #223 and #225.

## Tested / 試したこと

Ubuntu 24.04, x86_64: `gofmt`, `go vet` (amd64, 386, arm64) and `go test -count=1 ./...`. The check failed as it should for a new C file without a test, for a listed file that got a test, for a listed file that was deleted, and after the polkit agent's tests were removed.

**Not tested / 試していないこと:** `tests/idle_watch.py` was not run again; only its description changed.

## AI

Yes. Claude wrote the check, the list and this text, and ran the tests above.

## Checklist / 確認

- [ ] This PR is not based on leaked source code, or on decompiled or disassembled Microsoft binaries. / 流出したソースコードや、Microsoft のバイナリの逆コンパイル・逆アセンブルに基づいていません。
- [ ] It adds no Microsoft files and does not modify Windows binaries. / Microsoft のファイルを加えず、Windows のバイナリに手を加えません。
- [ ] I have read and understood the whole change. / 変更の全体を読み、理解しています。
- [ ] I have read [CONTRIBUTING.md](https://github.com/win4wine/win4wine/blob/master/CONTRIBUTING.md). / CONTRIBUTING.md を読みました。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

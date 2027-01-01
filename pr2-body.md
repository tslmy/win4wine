<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

## What and why / 内容と理由

Step 2 of #222. CI now starts a ReactOS session on every PR and uses it as a person would. Nothing changes for users.

- **`tests/reactos_session.py`** now also opens the Start menu, runs a file of an unknown type (Open With), opens My Computer from the desktop, and uses Show Desktop twice with a Linux window. It checks that the shell did not restart, then logs off as before.
- **`.github/workflows/session.yml`** runs it in the `Dockerfile`'s desktop, so that is tested too. It downloads ReactOS's official release, as `setup.sh` does, and uses no Windows medium.
- **Wine is built from `wine/` and cached.** Only a PR that changes `wine/` or its package list builds it again, in addition to the build in `wine.yml`. The first run, here and on master, also has to build it.

If it fails, the run keeps the session's logs and a screenshot.

## Tested / 試したこと

ReactOS shell, X11, x86_64, in Docker, with Wine built from master (4046453f). The workflow's commands, except the cache steps and the Wine build. The session was ready in about 40 seconds, the test took 5, and it passed in 4 of 4 runs.

It also finds a real bug: with `w4w` from before f1f2552b ("opening a file of an unknown type asks for a program"), it fails with `"Error" for a file of an unknown type`.

**Not tested / 試していないこと:** the workflow on GitHub before this PR, Wayland, and the other shells.

## AI

Yes. Claude wrote the test, the workflow and this text, and ran the tests above.

## Checklist / 確認

- [ ] This PR is not based on leaked source code, or on decompiled or disassembled Microsoft binaries. / 流出したソースコードや、Microsoft のバイナリの逆コンパイル・逆アセンブルに基づいていません。
- [ ] It adds no Microsoft files and does not modify Windows binaries. / Microsoft のファイルを加えず、Windows のバイナリに手を加えません。
- [ ] I have read and understood the whole change. / 変更の全体を読み、理解しています。
- [ ] I have read [CONTRIBUTING.md](https://github.com/win4wine/win4wine/blob/master/CONTRIBUTING.md). / CONTRIBUTING.md を読みました。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

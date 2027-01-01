<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

## What and why / 内容と理由

Step 3 of #222. CI now runs 41 of the probes in the ReactOS session, so the Wine patches behind them are tested on every PR. Nothing changes for users.

**This contains #223 and the PR for step 2**, which should go first. Only the last commit is new: `tests/reactos_probes.py`, its step in `session.yml` and its line in `docs/development.md`.

- **`tests/reactos_probes.py CONFIG [NAME...]`** has the list. A probe passes with exit code 0, a PASS and no FAIL.
- **Not in the list:** probes for another shell's look or medium, those that want arguments, and those that only print values to compare with Windows.

## Tested / 試したこと

ReactOS shell, X11, x86_64, in Docker, with Wine built from master (4046453f): 41 of 41 passed, in 2 of 2 runs, in under 2 minutes. `reactos_session.py` passed after them in the same session.

With the Wine of v0.22.0, five fail: `foreign-child`, `menu-owner-draw`, `minimized-menu`, `richedit-repaint` and `system-menu-hook`. So it does notice when patches are missing.

`shell-activation` is not in the list. It fails one check here ("owned tool activates its included app owner"), and I do not know yet whether the probe or win4wine is wrong.

**Not tested / 試していないこと:** the workflow on GitHub before this PR, Wayland, the other shells, and 64-bit builds of the probes.

## AI

Yes. Claude wrote the script, the workflow step and this text, and ran the tests above.

## Checklist / 確認

- [ ] This PR is not based on leaked source code, or on decompiled or disassembled Microsoft binaries. / 流出したソースコードや、Microsoft のバイナリの逆コンパイル・逆アセンブルに基づいていません。
- [ ] It adds no Microsoft files and does not modify Windows binaries. / Microsoft のファイルを加えず、Windows のバイナリに手を加えません。
- [ ] I have read and understood the whole change. / 変更の全体を読み、理解しています。
- [ ] I have read [CONTRIBUTING.md](https://github.com/win4wine/win4wine/blob/master/CONTRIBUTING.md). / CONTRIBUTING.md を読みました。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

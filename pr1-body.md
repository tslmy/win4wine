<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

## What and why / 内容と理由

Step 1 of #222. CI now runs the 46 scripts of `tests/` that need neither Wine nor a Windows medium, and compiles the probes. Nothing changes for users, except for the fix below.

- **`tests/run.sh [NAME...]`** runs them, each on an X server and a session bus of its own. It works on a developer's machine too.
- **`.github/workflows/tests.yml`** runs it on every PR, then `tests/build.sh`.

It needed these fixes:

- **The polkit agent** could exit before its last answers were sent, so the caller got `NoReply` instead of `Cancelled`. Two cases of `tests/polkit_agent.py` failed in 6 of 12 runs before, and in none of 12 after. This is a commit of its own.
- **Three probes** (`menu-owner-draw.c`, `minimized-menu.c`, `system-menu-hook.c`) had warnings that count as errors, and the first one stopped `tests/build.sh`.
- **`samba_setup.py`** passed only where Debian's Samba is installed.
- **`tests/build.sh`** stopped without Wine's source, which only `font-parser-test.exe` needs. It now skips that one and says so.

## Tested / 試したこと

Ubuntu 24.04 in Docker, x86_64, as an ordinary user, with the workflow's own commands. 42 of 46 passed at first. The other four passed after the polkit fix and a fix in `run.sh`; I ran only those four again. All 46 passed in this PR's first run on GitHub. The probes compile with Ubuntu 24.04's MinGW, except `font-parser-test.exe`, which needs Wine's source.

**Not tested / 試していないこと:** ARM64, and `font-parser-test.exe`. The scripts that need XP's, 2000's or 7's files are not in the list.

## AI

Yes. Claude wrote the script, the workflow, the fixes and this text, and ran the tests above.

## Checklist / 確認

- [ ] This PR is not based on leaked source code, or on decompiled or disassembled Microsoft binaries. / 流出したソースコードや、Microsoft のバイナリの逆コンパイル・逆アセンブルに基づいていません。
- [ ] It adds no Microsoft files and does not modify Windows binaries. / Microsoft のファイルを加えず、Windows のバイナリに手を加えません。
- [ ] I have read and understood the whole change. / 変更の全体を読み、理解しています。
- [ ] I have read [CONTRIBUTING.md](https://github.com/win4wine/win4wine/blob/master/CONTRIBUTING.md). / CONTRIBUTING.md を読みました。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

## What and why / 内容と理由

Step 1 of #228. Nothing changes for users. Each CI run now shows how much of the code the tests run, and a PR also shows the change from `master`. No third-party service or write access, and no PR fails because of a percentage.

**This PR contains #223. Please merge that one first;** only the last two commits are new here.

- **`tests/coverage/run.sh`** builds the Linux programs so that they count the lines that run (GCC's `--coverage`), then runs `tests/run.sh` and `w4w`'s Go tests. `report.py` writes the table from `gcovr`'s and Go's results.
- **`tests.yml`** has a second job, `coverage`, beside `tests`. Its table is in the run's summary, and the totals are a notice. A run on `master` keeps its numbers in the Actions cache, where PRs read them.

The first run has nothing to compare with: the change shows after this is merged and `master` has run once.

Now it shows (without the list of files):

| | Coverage |
|---|---|
| **Linux programs (C), lines** | **57.6%** |
| `bridge-wm/` | 78.5% |
| `greeter/` | 25.4% |
| `session/` | 69.9% |
| **w4w (Go), statements** | **29.2%** |

The Windows programs and the Wine patches are not measured.

## Tested / 試したこと

Ubuntu 24.04 in Docker, x86_64, as an ordinary user: `tests/coverage/run.sh` twice, about 7 minutes each. All 46 tests passed both times, and the two results differed in 5 lines of one file, so the report leaves out changes of 5 lines or fewer in a file. After that I changed only the report, and ran it again on the saved results, also with made-up changes.

**Not tested / 試していないこと:** the cache between `master` and a PR, which needs a run on `master`.

## AI

Yes. Claude wrote the scripts, the workflow and this text, and ran the tests above.

## Checklist / 確認

- [ ] This PR is not based on leaked source code, or on decompiled or disassembled Microsoft binaries. / 流出したソースコードや、Microsoft のバイナリの逆コンパイル・逆アセンブルに基づいていません。
- [ ] It adds no Microsoft files and does not modify Windows binaries. / Microsoft のファイルを加えず、Windows のバイナリに手を加えません。
- [ ] I have read and understood the whole change. / 変更の全体を読み、理解しています。
- [ ] I have read [CONTRIBUTING.md](https://github.com/win4wine/win4wine/blob/master/CONTRIBUTING.md). / CONTRIBUTING.md を読みました。

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

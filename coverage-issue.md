<!-- claude-projects-attribution: {"github_login":"tslmy"} -->
_Requested by **Ming** · [project thread](https://claude.ai/code/project/chan_01HJBvuGErJyN59XdEMLN2nw?thread=cmsg_01HJBvuGErJyN59XdEMLN2nwW9CvuPpijps89jLzvnzrxk)_

Follows from #222. Nobody can see today how much of the code the tests run, or whether a PR changes that. This proposes a way without a third-party service, account, token or action.

## What to measure

One number for all languages would hide more than it shows, so each part has its own:

| Part | Measured so far | With |
|---|---|---|
| `w4w` (Go) | 28.5% of statements | `go test -coverprofile` |
| The Linux programs (C) | about 52% of lines, with the tests of #223 | GCC's `--coverage` and Ubuntu's `gcovr` package |
| The Windows programs (C) | not measured | they run under Wine |
| The Wine patches | not measured | a percentage of Wine says little; the probes of #225 are the better signal |

## Step 1: on each PR

- CI writes a table into the run's job summary: each part, each folder, and the files that changed most.
- A run on `master` keeps its numbers in GitHub's Actions cache. A PR's run reads them and shows the change, such as "52.0% → 53.1% (+1.1)". PRs from forks can read that cache too.
- The change is also printed as a one-line notice.

The workflow needs no write access. GitHub deletes a cache that nobody used for 7 days; until the next run on `master`, a PR then shows only its own numbers.

**No PR fails because of a percentage.** The tests that need Windows' files don't run in CI, so the numbers are lower than what is really tested. #227 is the gate instead: a new C file needs a test.

## Step 2: badges in the README, if wanted

shields.io can read a badge's text from a JSON file. CI would write that file after each change of `master`. It needs a workflow with write access and a place for the file:

- **a separate branch** that only CI writes (preferred), or
- the wiki's repository. Its pages can be opened to everyone, but then anyone could change the number.

**Question for @mikuta0407:** do you want the badges, or is step 1 enough?

---
Written with AI (Claude), which also measured the numbers above.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01YGvbiWDsCJnx17Gu2nMxgD

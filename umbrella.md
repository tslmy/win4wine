Many recent fixes are for bugs that somebody met while using the shell. I'd like our tests to meet them first, and to do it automatically on every PR. This issue collects the work on that in one place. Comments on the plan and its order are welcome.

## Why

Two kinds of bugs matter here:

- **New ones.** In #222 I counted about 74 fixes between 25 December and 1 January that came without an automated test. Judging mostly by their titles, about 33 of those bugs could have shown up in a ReactOS session, which CI is allowed to run.
- **Regressions:** something that worked, until a change somewhere else broke it. For example, after a Wine update, double-clicking a folder in the Windows 7 shell failed with "The call failed" (64e2e74). The update had overwritten some of Windows 7's registry entries with Wine's. That fix came with a test, and CI still runs it on every PR.

win4wine is very exposed to the second kind. One change to Wine can affect four shells, on X11 and on Wayland, and that is too much to try by hand for each PR. The move to Wine 12 (#50) moves every Wine patch at once.

<details>
<summary><b>New to automated tests?</b> How one stops a regression, and how to add one</summary>

<br>

A test is a small program that uses win4wine and checks the result: "press the Windows key; the Start menu must open". CI runs the tests on each PR and shows a red cross if one fails. So the author of a change learns that it broke something before it is merged, even in a part they have never opened.

The best moment to write one is while fixing a bug:

1. Write a test that does what triggered the bug. **See it fail** without your fix.
2. Apply the fix, and see it pass.
3. Send both in the same PR. If a later change brings the bug back, the test fails.

If an AI tool writes the test, step 1 matters even more: a test that has never failed may not check anything. `tests/` has many examples to start from.

</details>

## Where we are

These maps show `master` at 4046453. Each box is a file or a Go package, and its size is lines of code. **Red** means that no test runs it, and **dark blue** that tests run at least 75% of it. Hatched boxes were not measured, which is not the same as 0%.

**What CI runs today:** 29% of the Go code, and none of the C code.

![Coverage map: what CI runs today](https://raw.githubusercontent.com/tslmy/win4wine/d981f59ba5fef64626a69480fb4dbac959f771b1/coverage-ci-today.png)

**The tests we already have, if CI ran them:** 58% of the C code that runs on Linux, and 34% of the Go code. This counts only the tests that need neither Wine nor Windows files.

![Coverage map: all tests measured](https://raw.githubusercontent.com/tslmy/win4wine/d981f59ba5fef64626a69480fb4dbac959f771b1/coverage-all-tests.png)

- **The quickest gain is to run what we already have.** Most of the blue in the second map is missing from the first only because nothing starts those tests.
- **Some red needs new tests or a whole session.** `session/supervisor.c` is at 0% here because its test needs a running ReactOS session. The setup code for Windows 2000 and 7 is at about 10%.
- **Some red needs people.** Many tests of the logon screens need files from a Windows disc, which must never be in CI.

Coverage only says that a line ran, not that its result was checked. I'd use it to find blind spots, not as a target. It should go up over time, and a big drop deserves a question in review.

## Goal and milestones

**The goal: we find shell bugs before users do, and fixed bugs stay fixed.**

| Milestone | Reached when |
|---|---|
| **1. CI runs the tests we have** | Every existing test that needs no Windows files runs on each PR, and the PR shows the coverage. The Wayland test counts for the next milestone. |
| **2. A user session passes in CI** | The ReactOS session of #224 passes on both X11 and Wayland, and the gaps of the Wayland test are filled (#231). |
| **3. The other shells are tested too** | With their own files, a maintainer can run the same session on XP, 2000 and 7, and the other tests that need those files, without setting up each test by hand. I'd propose to do that before each release. |
| **4. Every C file has a test** | The list of known gaps in #227 is empty, or says why a file needs no test. It has 32 of 102 files today. |

None of them is a percentage on purpose. A target like 80% would reward easy tests over useful ones, and the number can't count the tests that need Windows files.

**One habit helps more than any milestone: a bug fix comes with a test that fails without the fix**, wherever that is practical.

## Plan

An arrow means "has to come first". The purple boxes are the milestones.

```mermaid
flowchart LR
    W1["PR 232<br>Wayland<br>compositor test"] --> W2["Issue 231, step 2<br>Fill that<br>test's gaps"]
    W1 --> W3["Issue 231, step 3<br>ReactOS session<br>on Wayland"]
    P224["PR 224<br>ReactOS<br>session"] --> W3
    P224 --> I229["Issue 229<br>Same session on<br>XP, 2000 and 7"]
    P224 --> SIX["Issue 222<br>Six more tests<br>that need Wine"]
    P224 --> P225["PR 225<br>Probes of the<br>Wine patches"]
    P223["PR 223<br>Tests without<br>Wine or Windows"] --> P225
    P223 --> P230["PR 230<br>Coverage on<br>each PR"]
    P227["PR 227<br>New C files<br>need a test"] --> GAPS["Write tests for<br>the 32 C files<br>without one"]
    I50["Issue 50<br>Move to<br>Wine 12"] --> BIN["Issue 234<br>Download Wine<br>in CI"]
    WIN["Issue 233<br>Other tests that<br>need Windows files"]

    W2 --> M2(["Milestone 2<br>A user session<br>passes in CI"])
    W3 --> M2
    I229 --> M3(["Milestone 3<br>The other shells<br>are tested too"])
    WIN ---> M3
    SIX --> M1(["Milestone 1<br>CI runs the<br>tests we have"])
    P225 --> M1
    P230 --> M1
    P230 --> BADGE["Issue 228<br>README badges,<br>if wanted"]
    GAPS --> M4(["Milestone 4<br>Every C file<br>has a test"])
    M2 --> GOAL(["Goal<br>We find bugs before<br>users do, and fixed<br>bugs stay fixed"])
    M3 --> GOAL
    M1 --> GOAL
    M4 --> GOAL

    classDef review fill:#1a7f37,stroke:#1a7f37,color:#ffffff
    classDef draft fill:#57606a,stroke:#57606a,color:#ffffff
    classDef planned fill:#ffffff,stroke:#57606a,color:#1f2328,stroke-dasharray:5 4
    classDef other fill:#ddf4ff,stroke:#0969da,color:#1f2328
    classDef milestone fill:#8250df,stroke:#8250df,color:#ffffff
    classDef goal fill:#bf3989,stroke:#bf3989,color:#ffffff
    class P223,P224,P225,P227,P230,W1 review
    class BADGE,I229,W2,W3,WIN,GAPS,SIX,BIN planned
    class I50 other
    class M1,M2,M3,M4 milestone
    class GOAL goal
```

Green is ready for review, gray is a draft, a dashed border is planned, and light blue is work outside this plan. No milestone waits for the boxes that don't lead to one, but they are still worth doing.

**On every PR** (#222)
- [ ] #223
- [ ] #224
- [ ] #225 contains the two above, so it goes last
- [ ] Try the six scripts that need Wine and are in none of these PRs yet (listed in #222)
- [ ] #227
- [ ] Write tests for the C files on the list in #227, or note why one needs none

**Show what is tested** (#228)
- [ ] #230 contains #223
- [ ] Badges in the README, if wanted (the question is in #228)

**Wayland** (#231)
- [ ] #232 runs `tests/wayland_compositor.py` in CI. It needs the patched labwc, but no Wine and no GPU. In my trial it took about two minutes, including the build.
- [ ] Fill its gaps: full-screen windows, the next window after a program is killed, Alt+Tab and the Windows keys, snapping, and the primary monitor
- [ ] Run the session of #224 on Wayland too. In my trial, a folder window that was told to close right after it opened failed to close in 5 of 25 tries, but in none of 25 on X11. I have to check first whether that is a real bug, because I had mixed versions.

**With your own Windows files, on your own computer**
- [ ] #229
- [ ] #233

**Later**
- [ ] #234, after #50

Some things will still need people: real graphics cards, monitors and input devices, and how things look and feel.

Related: #143 and #182 let CI check that copied code stays the same.

## What would help

- **Reviews** of the green boxes. #223, #224 and #227 don't depend on each other.
- **Bugs that keep coming back.** If you have fixed or met one more than once, please name it here. Those deserve a test first.
- **People with an XP, 2000 or 7 disc** who would run #229 now and then. Your files stay on your computer.
- **Objections.** Is something missing, or in the wrong order?

---
I used AI (Claude) to measure the coverage, make the maps and draft this text.

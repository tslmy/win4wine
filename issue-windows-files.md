Split out from "Later" in #222.

Some tests need files of XP, 2000 or 7. They cannot run in CI, but everyone who has their own copies could run them the same way. Today each of these tests has its own arguments, such as `tests/xp_greeter.py ASSETS`, and I found no command that runs them all.

## Suggestion

One command that you point at what you have:

- **an ISO**, from which `w4w` extracts the files as it does for `setup.sh`, for the tests that run in Wine;
- **an installed Windows**, such as a VM, for the probes that compare Wine with the real one.

It skips what it has no copy for, and says so. It ends with a short summary to paste into a PR under "Tested", so that reviewers see which shells were tested.

The made-up user session of #229 is separate, because it is about one list of steps for every shell. It could be started by the same command.

Windows files stay on your computer. They must not be in the repository, in CI or in attachments.

## Done when

- [ ] one command runs the tests that need an ISO, and lists what it skipped
- [ ] it can run the probes on an installed Windows too
- [ ] `docs/development.md` says how to use it

---
I used AI (Claude) to draft this text.

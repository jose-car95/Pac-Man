---
description: Clean up after a PR is merged (back to main, update, delete branch)
---

The PR of the current branch has been merged. Clean up:

1. Note the current branch name, then confirm the PR is merged:
   `gh pr view --json state,mergedAt`. If it is not merged, stop.
2. `git switch main && git pull --rebase`.
3. Delete the local branch with `git branch -D <branch>` (squash merges
   are not detected by `-d`, so `-D` is expected here; the work is safe in
   `main`).
4. `git fetch --prune` to drop the deleted remote branch.
5. Show the last commits of main (`git log --oneline -5`) and suggest the
   next issue in **Ready** (`gh issue list --state open`).

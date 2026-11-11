---
description: Rebase the current branch on the latest main
---

Bring the current branch up to date with `main`.

1. Check we are not on `main` and the working tree is clean (stash or
   commit first, asking the developer).
2. `git fetch origin` and `git rebase origin/main`.
3. If there are conflicts: show each conflicting file, explain in Spanish
   what each side changed, propose the resolution, and only continue
   (`git add <file>` + `git rebase --continue`) after the developer agrees.
   `git rebase --abort` is always a safe way back.
4. Run `make lint` and `make test`.
5. If the branch was already pushed, update it with
   `git push --force-with-lease` (explain why it is needed and that it is
   safe because the branch is ours).

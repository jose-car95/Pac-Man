---
description: Push the current branch and open a pull request with the template
---

Open a pull request for the current branch.

1. Check we are not on `main` and that the working tree is clean
   (otherwise suggest `/commit`).
2. Sync with main first: `git fetch origin` and, if `main` moved,
   `git rebase origin/main` (resolve conflicts with the developer).
3. Run `make lint` and `make test` one last time.
4. Push: `git push -u origin <branch>` (after a rebase of our own branch,
   `--force-with-lease` is allowed; say so before running it).
5. Create the PR with `gh pr create --base main`:
   - Title: Conventional Commit format (it becomes the squash commit).
   - Body: fill `.github/pull_request_template.md` in English, including
     `Closes #<issue>` taken from the branch name.
   - Reviewer: the other developer (GitHub `jose-car95` ↔ `AbelM98`;
     check who you are with `gh api user --jq .login`), added with
     `--reviewer <login>`.
   - No AI attribution in the title or body.
6. Give the developer the PR URL and remind them: merge only with CI green
   (and the other developer's approval when there are two of us), using
   **Squash and merge**. Never merge it yourself.

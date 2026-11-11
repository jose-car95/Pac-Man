---
description: Start working on a GitHub issue (update main, create the branch, assign it)
argument-hint: <issue-number>
---

Start working on issue #$ARGUMENTS.

1. Run `git status`. If there are uncommitted changes, stop and ask the
   developer what to do with them.
2. Read the issue with `gh issue view $ARGUMENTS` and summarise it in Spanish
   in 2–3 lines (goal and acceptance criteria).
3. Update main: `git switch main && git pull --rebase`.
4. Pick the branch type from the issue (`feat`, `fix`, `refactor`, `test`,
   `docs`, `chore`, `ci`) and create the branch
   `<type>/$ARGUMENTS-<short-kebab-description>` with `git switch -c`.
5. Assign the issue to the current developer:
   `gh issue edit $ARGUMENTS --add-assignee @me`.
6. Remind the developer to move the issue to **In progress** on the Project
   board (or do it with `gh project item-edit` if they ask).
7. Propose a short plan (files to touch, tests to write) and wait for
   confirmation before writing code.

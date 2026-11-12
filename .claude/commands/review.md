---
description: Review a teammate's pull request against the team checklist
argument-hint: <pr-number>
---

Help the developer review PR #$ARGUMENTS. You never approve or merge it:
the decision is the developer's.

1. Read it: `gh pr view $ARGUMENTS` and `gh pr diff $ARGUMENTS`, and the
   CI status with `gh pr checks $ARGUMENTS`.
2. Check it against the team rules in `CLAUDE.md`:
   - Dependency rule respected (`game/` does not import `ui/`; only the
     adapters import `pygame` / `mazegenerator`; no global `random`).
   - pygame used only through functions listed in the README table
     *Graphics Library and MLX Equivalence*.
   - No path can end in a traceback (errors handled, clear messages).
   - Type hints, Google-style docstrings, no lambdas, context managers.
   - Tests for new logic; `make lint` and `make test` green.
   - Small, focused change; PR title in Conventional Commit format;
     `Closes #<n>` present.
3. Report in Spanish: a short summary of what the PR does, then findings
   grouped as **Bloqueante** / **Sugerencia** / **Pregunta**, each with
   file and line.
4. If the developer wants, draft the review comments in English so they can
   post them with `gh pr review $ARGUMENTS --comment` or
   `--request-changes`.

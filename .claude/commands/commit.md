---
description: Lint, test and commit the current changes with a Conventional Commit message
---

Commit the current work.

1. Make sure we are NOT on `main` (`git branch --show-current`). If we are,
   stop and suggest `/start-issue`.
2. Run `make lint` and `make test`. If anything fails, fix it (or explain
   the failure in Spanish) before committing. Never use `--no-verify`.
3. Review `git status` and `git diff`. Do not stage `.venv/`, caches,
   builds, `highscores.json`, secrets or anything under `vendor/`.
4. If the changes mix unrelated things, propose splitting them into several
   small commits.
5. Write the message in English, Conventional Commits format:
   `<type>(<scope>): <imperative summary>` (≤ 72 chars), where scope is the
   layer: `config`, `maze`, `game`, `ai`, `highscore`, `ui`, `build`,
   `docs`. Add a short body only if the "why" is not obvious.
6. No AI attribution of any kind in the message (no `Co-Authored-By`,
   no "Generated with").
7. Show the developer the message, then commit.

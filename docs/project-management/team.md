# Team organisation

| Name | Login | Role (initial suggestion) |
|---|---|---|
| José | jose-car | Tooling, config, maze adapter and Board, game logic, ghost AI, assets |
| Abel | `<login2>` | pygame backend, game loop and scenes, HUD, input, highscores, packaging |

Each issue carries the label `owner:jose` or `owner:abel` with its
suggested owner (both labels for shared work).

## How work is split

- The split above is a **starting suggestion, not ownership**. Whoever is
  free takes the next issue in **Ready**, assigns it to themselves and moves
  it to **In progress**. That way nobody waits and two people never work on
  the same issue.
- Contracts between layers (`Renderer`, `MazeProvider`, game session and
  events) are defined first, so any issue can be taken by anyone.
- Both of us must understand the whole code base (recode during the
  defense): reviews are the main way to share knowledge.

## Workflow

One issue → one branch → one pull request. Details and conventions in
[`CLAUDE.md`](../../CLAUDE.md).

- `main` is protected by convention (the private repository on GitHub Free
  cannot enforce branch protection, see D-005): a local `pre-push` hook
  blocks direct pushes, and Claude Code is configured not to push to `main`.
- Merge only with CI green, using **Squash and merge**.
- While only one developer is active, they merge their own PRs once CI is
  green. With two developers, each PR is approved by the other first.

## How decisions are made

Small decisions: in the PR discussion. Design or process decisions: an
entry in [decisions.md](decisions.md), agreed by both.

## Log

Blocking points, conflicts and how they were solved.

| Date | What happened | How it was solved |
|---|---|---|
| | | |

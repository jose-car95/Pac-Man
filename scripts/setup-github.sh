#!/usr/bin/env bash
# One-time GitHub setup for the Pac-Man repository.
#
# Requirements: gh CLI authenticated as the repository owner, with the
# "project" scope for the Project board:
#     gh auth refresh -s project
#
# Usage:
#     scripts/setup-github.sh [teammate-login]
#
# Safe to run more than once: existing labels and milestones are kept.

set -euo pipefail

REPO="jose-car95/Pac-Man"
OWNER="jose-car95"
TEAMMATE="${1:-}"

step() { printf '\n==> %s\n' "$1"; }

step "Merge settings: squash only, delete branches after merge"
gh repo edit "$REPO" \
    --enable-squash-merge \
    --enable-merge-commit=false \
    --enable-rebase-merge=false \
    --delete-branch-on-merge \
    --allow-update-branch

if [ -n "$TEAMMATE" ]; then
    step "Inviting $TEAMMATE as collaborator"
    gh api -X PUT "repos/$REPO/collaborators/$TEAMMATE" --silent
fi

step "Labels"
create_label() {
    gh label create "$1" --repo "$REPO" --color "$2" \
        --description "$3" --force >/dev/null
    echo "  $1"
}
create_label "type:feature"    "1d76db" "New functionality"
create_label "type:bug"        "d73a4a" "Something is broken"
create_label "type:task"       "c5def5" "Setup, refactor, docs, tooling"
create_label "area:config"     "fbca04" "Config loading and validation"
create_label "area:maze"       "fbca04" "Maze adapter and Board"
create_label "area:game"       "fbca04" "Game rules and entities"
create_label "area:ai"         "fbca04" "Ghost behaviour"
create_label "area:highscore"  "fbca04" "Highscore storage"
create_label "area:ui"         "fbca04" "Rendering, input, scenes"
create_label "area:packaging"  "fbca04" "PyInstaller and itch.io"
create_label "area:docs"       "fbca04" "README and project management"
create_label "priority:high"   "b60205" "Do it first"
create_label "priority:low"    "0e8a16" "Nice to have"

step "Milestones"
create_milestone() {
    local existing
    existing=$(gh api "repos/$REPO/milestones?state=all&per_page=100" \
        --jq '.[].title')
    if grep -qxF "$1" <<<"$existing"; then
        echo "  $1 (exists)"
    else
        gh api "repos/$REPO/milestones" -f title="$1" \
            -f description="$2" --silent
        echo "  $1"
    fi
}
create_milestone "M0 Bootstrap" \
    "Repository, tooling, contracts between layers"
create_milestone "M1 Config and maze" \
    "Config loader, maze adapter, Board, tests"
create_milestone "M2 Game logic" \
    "Playable rules without graphics, fully tested"
create_milestone "M3 Rendering and scenes" \
    "pygame backend, game loop, menus, HUD, pause"
create_milestone "M4 Ghosts, highscores, cheats" \
    "Ghost AI, persistent top 10, cheat mode"
create_milestone "M5 Packaging and docs" \
    "PyInstaller build on itch.io, README, project docs"

step "Project board"
PROJECT_NUMBER=$(gh project list --owner "$OWNER" --format json \
    --jq '.projects[] | select(.title == "Pac-Man") | .number' | head -n 1)
if [ -z "$PROJECT_NUMBER" ]; then
    PROJECT_NUMBER=$(gh project create --owner "$OWNER" --title "Pac-Man" \
        --format json --jq '.number')
    gh project field-create "$PROJECT_NUMBER" --owner "$OWNER" \
        --name "Area" --data-type SINGLE_SELECT \
        --single-select-options \
        "config,maze,game,ai,highscore,ui,packaging,docs" >/dev/null
    gh project field-create "$PROJECT_NUMBER" --owner "$OWNER" \
        --name "Size" --data-type SINGLE_SELECT \
        --single-select-options "S,M,L" >/dev/null
    echo "  created project #$PROJECT_NUMBER"
else
    echo "  project #$PROJECT_NUMBER exists"
fi
gh project link "$PROJECT_NUMBER" --owner "$OWNER" --repo "$REPO" \
    >/dev/null 2>&1 || true

step "Adding open issues to the Project"
gh issue list --repo "$REPO" --state open --limit 200 \
    --json url --jq '.[].url' |
while read -r url; do
    gh project item-add "$PROJECT_NUMBER" --owner "$OWNER" --url "$url" \
        >/dev/null
    echo "  $url"
done

cat <<EOF

Done. Finish these steps in the browser (GitHub CLI cannot do them):
  1. Project "Pac-Man" -> Status field: set the options to
     Backlog, Ready, In progress, In review, Done.
  2. Project -> Workflows: enable "Auto-add to project" (repo $REPO),
     "Item closed" -> Done and "Pull request merged" -> Done.
  3. Project -> New view -> Roadmap (timeline by milestone).
EOF

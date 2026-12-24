---
name: commit-and-push
description: Commit and push every change made in this repository straight to main. Use after editing any file in this repo, before ending the turn.
---

# Commit and Push

This folder is the git repository `github.com/u9g/the-farmer-was-replaced` (branch `main`). Commit and push every verified change straight to `main` in the same turn without asking — no feature branches and no PRs.

## Steps

1. Run `git status --short` to review changes.
2. Stage only the files you changed by name (never `git add -A`). Keep scratch files in `/tmp/` so untracked clutter never accumulates in the repo.
3. Commit with a concise message describing the change, measured delta / error bar, failure count, and AST count when editing `run_reset.py`. Do not include AI attribution (`Co-Authored-By`, "Generated with", etc.).
4. Run `git push`. If rejected, run `git pull --rebase` and push again.
5. Include the commit link in your reply: `https://github.com/u9g/the-farmer-was-replaced/commit/<sha>`.

## Keep Tooling Lean

Prefer existing simulator features (`--trace`, `--profile`, `--audit`, `UNLOCK_TSV`, `COV_SEEDS`, `COMPUTE_FN`, `GIVE_AT`) over adding one-off helper scripts or new simulator env vars.

## Save-Folder Safety Rules

- **Never publish or touch `save.json` or `__builtins__.py` with git.** Both are gitignored. Never run `git add`, `git diff`, or `git show` on `save.json`.
- **Keep `.git` as a pointer file in a live game save folder** (never `git init` or re-clone inside it).
- **Keep scratch `.py` and `.tsv` files out of the repo root** (use `/tmp/`).

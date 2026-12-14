---
name: commit-and-push
description: Commit and push every change made in this repository straight to main. Use after editing any file in this repo, before ending the turn.
---

# Commit and Push

This folder is the git repository `github.com/u9g/the-farmer-was-replaced` (branch `main`). Commit and push every change you make straight to `main` in the same turn without asking first—no feature branches and no PRs.

## Steps

1. Run `git status --short` to review what changed.
2. Stage only the files you changed by name (never `git add -A`). Leave any other modified or untracked files alone unless the user asked to commit them.
3. Commit with a short message describing what changed and why. Do not include AI attribution (`Co-Authored-By`, "Generated with", etc.).
4. Run `git push`. If rejected, run `git pull --rebase` and push again.
5. Include the commit link in your reply: `https://github.com/u9g/the-farmer-was-replaced/commit/<sha>`.

## After an Optimization

If your change is a non-obvious speedup, ask whether a general profiling, what-if, or diagnostic option in `.claude/skills/tfwr-sim/tfwr_sim.rs` would have surfaced it sooner. When it makes sense (skip one-off or obvious cases), add it and commit it with or right after the optimization.

## Save-Folder Safety Rules

- **Never publish or touch `save.json` with git (and never publish `__builtins__.py`).** Both are gitignored. Do not run `git add`, `git diff`, or `git show` on `save.json`: the running game rewrites it every 30 seconds with `File.Replace`, and holding it open causes the entire game save—including code—to fail.
- **Keep `.git` as a pointer file in the live game save folder.** On Windows, `.git` points to `%USERPROFILE%\.gitdirs\the-farmer-was-replaced.git` because the game copies the whole save folder into `..\..\Backup\` on every save; a real `.git` directory breaks saves and backup cleanup. Never run `git init` or re-clone inside the save folder.
- **Keep scratch `.py` files out of the save folder.** The game deletes unrecognized `.py` files when it saves.

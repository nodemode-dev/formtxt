# Branching Model

The branch structure for FormTxt. The project is maintained by its owner and co-owner with agents doing much of the work, so the process is light: one protected release branch, short-lived work branches, and every change landing through a pull request merged with a merge commit.

## The branches

```
main ──────●──────────●──────────●──────── protected, always releasable, tagged v*.*.*
            \        /  \        /
             fix/...      feat/...           work branches, short-lived,
                                             deleted after merge
```

| Branch | Role | Rules |
|---|---|---|
| `main` | The release branch, releasable at any commit | Protected. Only maintainers push; every change arrives as a pull request. No force-push. Releases are tagged `vX.Y.Z` on main by formcompiler's draft release. |
| `feat/<topic>-<x.y.z>` | New capability | Branch from `main`, pull request back to `main`. |
| `fix/<topic>-<x.y.z>` | Bug fix | Branch from `main`, pull request back to `main`. |
| `docs/<topic>` | README, wiki, build notes only | Branch from `main`, pull request back to `main`. |
| `chore/<topic>` | Tooling, scripts, dependencies, CI | Branch from `main`, pull request back to `main`. |
| `compile_vX.Y.Z` | Reserved for formcompiler | Created or moved only by `formai-build`. Never create or push one by hand. |

Recent examples from the history: `feat/android-suite-0.41.0`, `fix/android-build-0.41.1`, `fix/vite-8.3.8`.

## Workflow

1. `git switch main && git pull`, then `git switch -c fix/<topic>-<x.y.z>`.
2. Read the HASHOUT log entries for the area, make hand-made surgical edits, and add a log entry.
3. Commit in small steps: `type(scope): subject (x.y.z)`. nodemode-ai's own work has one author and committer, `nodemode-ai <mackin@nodemode.ai>`; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased. No attribution trailers; no emoji.
4. The last commit of a release branch is `chore(release): <version>, <summary>`, moving every version site together (listed in the wiki's Releasing page).
5. `fpush` signs the commits, opens the pull request into `main` and merges it with a **merge commit** once the five checks (`frontend`, `backend`, `test`, `window`, `scripts`) pass. Never squash and never rebase-merge.
6. Delete the branch after the merge.

## Versioning and tags

Semver. Tags read `v` then three dot-separated integers, always with dots (`v0.41.1`). Tags live on `main` only and come from the draft release formcompiler opens after `formai-build` starts it.

## GitHub protection settings

Set once in the GitHub UI under Settings, Branches (or a ruleset):

- Default branch: `main`
- `main`: require a pull request and one approval, require the five `ci` checks, allow merge commits only, block force pushes, block deletions

## The wiki

Edit pages in `.docs/wiki/` on a `docs/*` branch. `.github/workflows/wiki.yml` publishes the folder to the GitHub wiki on every push to `main` that touches it. The GitHub wiki needs one page created by hand once before the first publish.

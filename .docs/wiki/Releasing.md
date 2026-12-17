# Releasing

FormTxt builds no release in this repository. formcompiler (the nodemode-dev/formcompiler repository) builds, signs and drafts every release from its registry file apps/formtxt.json, at a commit on `main` whose `ci` workflow passed. Its version is read from `src-tauri/tauri.conf.json`.

## The flow

1. **The release commit.** The last commit of the branch bumps every version site together: `chore(release): <version>, <summary>`. `CHANGELOG.md` gets the release's section (`## 0.41.1 · 2026-12-16`), which formcompiler copies into the draft release.
2. **The pull request.** `fpush` signs the commits, opens the pull request and merges it with a merge commit once the five checks pass. Never squash.
3. **The build.** The owner runs `formai-build`. It offers FormTxt when the version on `main` is new and, after the owner types `BUILD`, creates or moves the `compile_vX.Y.Z` branch to main's head, which starts formcompiler's release. Never create or push a `compile_v*` branch by hand.
4. **What formcompiler builds.** Desktop builds for `macos-arm64`, `macos-x64`, `linux-x64` and `windows-x64`: `./formtxt install`, `./formtxt install-desktop`, then `./formtxt desktop build` (Linux with `--bundles deb,appimage`; Windows through `formtxt.bat` and `setup/desktop_build.bat`). The **experimental android extra** runs `setup/build_android "$FORMCOMPILER_VERSION"` on Ubuntu 24.04 with Python 3.13 and Java 17, Rust's `aarch64-linux-android` target, and attaches `release-dist/*.apk` · see [[Android]].
5. **Publish.** The owner reviews the draft `vX.Y.Z` release and publishes it.

## Version sites

From the last release commits (`git show --stat 6230f8b`, and the list in `c0d1e13`'s message):

| Site | Field |
|---|---|
| `frontend/src/version.ts` | `VERSION`, read by `./formtxt help` |
| `backend/app/__init__.py` | `__version__` |
| `frontend/package.json`, `frontend/package-lock.json` | `version` (the lockfile's two fields) |
| `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock`, `src-tauri/tauri.conf.json` | The shell's version; formcompiler and the Android build read `tauri.conf.json` |
| `README.md` | The version badge, the Live status badge and the Version line |
| `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md` | The current build version |
| `demo/assets/demo.js`, `demos/paper/assets/demo.js`, `demos/newsletter/assets/demo.js` | The demos, rebuilt with `npm run demo` in `frontend` |
| `CHANGELOG.md` | The release's section |

## Notices

`python setup/notices.py --check` fails when `THIRD-PARTY-NOTICES.txt` does not cover what ships; CI's `test` job runs it. `NOTICE.md` lists what each component is and why, and must name every new dependency before it is used.

## Related

[[Development-Workflow]] · [[Desktop-Shell]] · [[Android]]

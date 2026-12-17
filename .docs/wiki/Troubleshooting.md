# Troubleshooting

Real failure modes from `CHANGELOG.md`, `BUILD_NOTES.md` and the HASHOUT logs, each with its fix. The version in parentheses is the release that fixed or explained it.

## Running from source

| Symptom | Cause and fix |
|---|---|
| Every `/api` call from a browser tab answers 403 | The tab does not hold the window key. Open the exact address `./formtxt` prints, with its `#claim=` code; without a terminal there is no code, so use the app |
| `./formtxt cli run` or an agent is refused | The window must be open, and the person must answer Allow once in it. Allow outside agents (Preferences, Privacy) never skips that question for `run_command` |
| `npm audit` fails in the `frontend` job | A dependency advisory; v0.41.1's follow-up moved to Vite 8.3.8 for GHSA-p4f5-76q4-ffq7 |
| The `scripts` job fails on Markdown | An em dash or emoji in a tracked `.md` file; replace it |
| The `scripts` job fails on icons | A sparkle crept in; list it in `frontend/src/data/retired-icons.json` or remove it (`./formtxt icons --check`) |

## Desktop app

| Symptom | Cause and fix |
|---|---|
| "FormTxt is already running" on start | Only one engine uses a data folder at a time; close the other copy. An engine left by an older version (v0.35.0 or before) has to be ended by hand |
| The engine does not start | The message shows its last lines, exit code and the log, Logs/formtxt-engine.log in the FormTxt folder; FormTxt waits at most 90 seconds |
| The Linux AppImage crashes at start on Wayland | Fixed in v0.40.0: it uses the system's Wayland libraries; `FORMTXT_BUNDLED_WAYLAND=1` keeps its own |
| A Windows update stops with a file in use | Fixed in v0.40.0: the installer stops a running engine first (`src-tauri/windows/hooks.nsh`) |
| Claude Code, Chat or Codex will not start on Windows | Fixed in v0.40.0: settings go in a private file and the first message is typed in once the tab is ready; a program in a folder with spaces is started by its short name |
| Recovery copies or window preferences lost after a restart | Fixed in v0.38.1: the engine keeps the same port between launches |
| A menu runs past the bottom of a short window | Fixed in v0.39.0: menus open under the bar, at most three quarters of the window tall, and scroll |

## Builds

| Symptom | Cause and fix |
|---|---|
| The Windows build stops with "hash mismatch of downloaded file" | A tool Tauri downloads for the installer arrived damaged; `setup/desktop_build.bat` tries once more after 15 seconds (v0.39.1) |
| The Android build cannot finish on the PDF library | The newest one needs a picture library Android lacks; v0.41.1 uses the previous release on Android |
| The Android build stops downloading Python | A busy server turned it away; `setup/build_android` tries a second copy and checks the file (v0.41.1) |
| The Mac app is refused by Apple's notary | The engine must carry its Python library once, as a plain file (v0.34.0, `backend/HASHOUT_LOG.md`) |

## Documents

| Symptom | Cause and fix |
|---|---|
| A scanned PDF opens as pictures | OCR needs `rapidocr_onnxruntime`, which is not available on Android; on a desktop install it from `backend/requirements.txt` |
| A macro holding a terminal, cloud or password command does not run | By design since v0.38.1: those commands are the person's only |

## Related

[[Getting-Started]] · [[Desktop-Shell]] · [[Android]]

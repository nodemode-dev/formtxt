# Desktop Shell

The desktop app is a Tauri 2 shell (`src-tauri/`) around the engine frozen with PyInstaller (`backend/formtxt_engine.py`, shipped as the sidecar `formtxt-engine`). The shell starts the engine, waits for its address and window key, opens the window on the page the engine serves, and ends the engine with the app. The page may call only a short list of shell commands.

## Layout

| Path | What lives there |
|---|---|
| `src-tauri/tauri.conf.json`, `src-tauri/tauri.macos.conf.json` | Identifier `ai.nodemode.formtxt`, version site, `externalBin` (the frozen formtxt-engine, written into src-tauri/binaries by the freeze), bundles; macOS overrides |
| `src-tauri/tauri.windows.conf.json` | Windows: the engine's folder `formtxt-engine-files`, placed beside the app, so the engine unpacks nothing at a start |
| `src-tauri/src/main.rs` | Start: the sidecar, the key handed only to the engine's own origin, the commands below, window state |
| `src-tauri/src/engine_start.rs`, `win_job.rs`, `packaged.rs` | Waiting for the engine (90 s at most), its last log lines on failure, a Windows job object so the engine ends with the app, packaged paths |
| `src-tauri/src/titlebar.rs`, `traffic_lights.rs`, `window_state.rs` | Linux's choice of titlebar (a titlebar.json file in the app's config folder), the macOS title, the window's saved size |
| `src-tauri/src/text_edit.rs`, `ui_scale.rs`, `reveal.rs`, `desktop_entry.rs`, `system_wayland.rs` | Edit actions in text fields, interface size as page zoom, `app_ready`, the AppImage's menu entry, system Wayland libraries |
| `src-tauri/src/browser_menu.rs` | Hides the browser's right-click menu in frames the page cannot reach, such as the player of an online video |
| `src-tauri/src/close_wait.rs` | Holds the window's close until the page says the document is saved; a page that does not answer is closed after 3 seconds, and after a failed save the next click closes the window |
| `src-tauri/capabilities/` | The page's permissions |
| `src-tauri/windows/hooks.nsh` | The NSIS installer stops a running engine before replacing files |
| `src-tauri/entitlements.plist`, `src-tauri/build.rs` | macOS signing entitlements, build checks |
| `setup/freeze_backend`, `setup/desktop_build`, `setup/desktop_dev`, `setup/install_desktop`, `build_app` | Freezing and building |

## How it works

`./formtxt desktop build` runs `setup/build_frontend`, `setup/freeze_backend` (the engine with its fonts, dictionaries and WordNet data) and `tauri build`. At launch the shell starts `formtxt-engine`, reads the engine's address and key, and opens the main window there. On Linux and Windows the main window has no decorations: FormTxt draws its own titlebar with the menus and window buttons. On macOS the window keeps its titlebar and the menus are only in the global menu bar. The engine keeps the same port between launches.

The page may call `set_window_title`, `app_ready`, `text_edit`, `system_fonts`, `desktop_entry_status`, `desktop_entry_set`, `ui_scale_get`, `ui_scale_set`, `titlebar_get`, `titlebar_set`, `window_store_set` and `close_answer`, plus the window calls its caption buttons and resize edges need, and page zoom.

## The contract

1. Keep the capability list as small as it is; a new shell command is added to `main.rs`, `build.rs` and the capability together.
2. The engine never runs from inside the installed app folder for files it writes; work happens in the data folder.
3. The shell's version in `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` and `src-tauri/tauri.conf.json` moves with every release; the Android build reads its version from `tauri.conf.json` too.

## Gotchas

- The Linux AppImage uses the system's Wayland libraries when present; `FORMTXT_BUNDLED_WAYLAND=1` keeps its own copies.
- On Windows the engine is built with no console window; `FORMTXT_ENGINE_WINDOWED=0` before a build gives a console build.
- The Windows build retries once when a tool Tauri downloads for the installer arrives damaged ("hash mismatch of downloaded file").

## Related

[[Architecture]] · [[Releasing]] · [[Troubleshooting]]

---
name: android-providers-menus
description: FormTxt on Android, its language model providers and its titlebar and menus. Use when changing the Android shell (android/, setup/build_android, backend/formtxt_android.py, requirements_android.txt), the window's Android form factors, the Termux agents or Providers dock tabs, FormSlot, the provider setting (presets, your own provider, keys, the endpoint per model), the encrypted secrets file, the own titlebar on Linux and Windows, the Linux desktop-titlebar setting, or the macOS global menu.
---

# android-providers-menus

Three family contracts meet here. Read the area's HASHOUT_LOG before editing: `android/HASHOUT_LOG.md`, `backend/HASHOUT_LOG.md` (section "after v0.40.0") and `frontend/HASHOUT_LOG.md`.

## Android

| Path | What lives there |
| --- | --- |
| `android/` | FormPDF's Kotlin shell renamed: `MainActivity` (WebView, file in and out, the `FormtxtAndroid` bridge), `Engine` (Chaquopy, once per process), `Files`, `SecretKey` (the Android Keystore wrap of the secrets key), and the family's shared `Termux.kt` and `EngineProvider.kt` |
| `android/app/src/main/AndroidManifest.xml` | `.ftxt`, Word, OpenDocument text, RTF, Markdown, HTML and plain text in the VIEW and SEND filters; no custom permission; the exported `EngineProvider` answers same-signer callers only |
| `backend/formtxt_android.py` | `start(home, native, secret)` serves the engine on a free 127.0.0.1 port and answers the address and the window key |
| `backend/requirements_android.txt` | Chaquopy-installable pins; no OCR, no PTY, no PyInstaller |
| `setup/build_android` | the APK, with FormSlot built for `aarch64-linux-android` as `libformslot.so` and the notices from `setup/notices_android.py` |
| `frontend/src/android.ts`, `dock-tabs.ts`, `styles/android.css` | `__FORM_PLATFORM__` form factors, downloads to the save sheet, shared files in, the Termux agents and Providers tabs |

Rules: `minSdk 34`; `Termux.kt` and `EngineProvider.kt` change only by copying the family's new reference with the package line kept; every program the APK runs ships in `jniLibs` and runs as its own process; a feature Android cannot run says so in plain words. Build with `setup/build_android [version]`.

## Providers

`backend/app/services/ai/settings.py` keeps `providers` (nine presets and `custom-N` entries, `key_ref` `provider:[id]`) and `assistant.enabled` in `ai.json`; keys go to `services/secrets.py` (system keychain, else the encrypted file). `services/ai/providers.py` picks the endpoint per model (`wire`). The AI settings dialog and Preferences, AI are the two editors; both read `GET /api/ai/status` and write `POST /api/ai/settings`.

## Titlebar and menus

`src-tauri/src/titlebar.rs` decides decorations before the window is built and tells the page through `__FORMTXT_TITLEBAR`. `frontend/src/ui/shell/caption-buttons.ts` draws the app mark, the window buttons and the Linux resize edges; `native-menu.ts` builds the macOS global menu from the same menu list `word-menus.ts` gives the in-window menu bar. Never draw a menu bar inside a window on macOS. One command registry (`engine/registry.ts`) feeds menus, shortcuts, the palette, the AI panel and MCP.

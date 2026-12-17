# Android

FormTxt for Android is the same window and engine as the desktop app, packaged as an APK for Android 14 or later (API 34) on 64-bit Arm (`arm64-v8a`): tablets, Samsung DeX, Chromebooks and phones. Chaquopy runs the engine's Python inside the app on 127.0.0.1, and an Android WebView shows the window. It is built by formcompiler's **experimental** `android` extra (since v0.41.0); this repository does not run the APK, so treat it as in testing. The app's own notes are `android/README.md`.

## Layout

| Path | What lives there |
|---|---|
| `setup/build_android` | Builds `release-dist/formtxt-<version>-android-arm64.apk`; the version defaults to `src-tauri/tauri.conf.json` |
| `setup/android_wheels.py`, `setup/notices_android.py`, `setup/licence_texts_android/` | Wheels nobody publishes for Android (pydantic-core), the APK's notices |
| `android/app/src/main/java/ai/nodemode/formtxt/MainActivity.kt` | The WebView; files in (`ACTION_OPEN_DOCUMENT`, VIEW and SEND intents, shared text); saving and sharing out |
| `android/app/src/main/java/ai/nodemode/formtxt/Engine.kt`, `EngineProvider.kt` | Starts Python once per process; publishes the engine's address, key and `/mcp` to other Form apps signed with the same key |
| `android/app/src/main/java/ai/nodemode/formtxt/Files.kt`, `SecretKey.kt`, `FormtxtApp.kt` | Files in and out, the secrets key in the Android Keystore, the application class |
| `android/app/src/main/java/ai/nodemode/formtxt/Termux.kt` | The suite's shared Termux bridge |
| `android/app/src/main/AndroidManifest.xml` | Intent filters for `.ftxt`, Word, OpenDocument text, RTF, Markdown, HTML and plain text |
| `backend/formtxt_android.py`, `backend/requirements_android.txt` | The engine's start inside the app; its packages |
| `android/HASHOUT_LOG.md` | The app's log |

## How the APK is built

`setup/build_android <version>` needs Java 17, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13`, Rust with the `aarch64-linux-android` target and a FormSlot checkout (`FORMSLOT_SRC`, default `../formslot`, cloned when missing); it installs NDK 28.2 unless `NDK_HOME` names one. It builds the window, the Android wheels, FormSlot for `aarch64-linux-android` (carried in the APK as lib/arm64-v8a/libformslot.so, its own GPL-3.0 program started over MCP on stdio), stages the engine for Chaquopy, writes the notices and runs Gradle. Versions: AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Gradle 8.14.3; `minSdk 34`, `targetSdk 35`.

Signing uses the family release key when `FORMAI_ANDROID_KEYSTORE`, `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set (the `FORMPDF_ANDROID_*` names are fallbacks), and Android's debug key otherwise. formcompiler's registry file declares the extra with Python 3.13, Java 17 and `setup/build_android "$FORMCOMPILER_VERSION"`.

## What works and what does not

| Area | On Android |
|---|---|
| Editing, the ribbon and menus, templates, review, references, exports | Works; the menu row shows on every form factor and scrolls sideways when narrow |
| Layouts | `desktop` (1024 dp or wider with a mouse), `tablet` (600 dp or wider, touch-sized), `phone` (one column), set in `window.__FORM_PLATFORM__` before the first script |
| Opening files | From Files, Drive, mail or any app, and Share to FormTxt; shared text becomes a new document |
| Saving and exporting | Every save goes through `ACTION_CREATE_DOCUMENT`, Android's save sheet: the person picks the place and name (device, SD card or a cloud provider) |
| AI features | Work with the provider set in Preferences, AI; Ollama is reached by its address |
| Agents | Claude Code, Codex, OpenCode and Grok Build run in **Termux** from the dock's Termux agents tab, which asks for Termux's `RUN_COMMAND` permission and explains `allow-external-apps=true` |
| Terminal tabs, Chat with Claude Code, Cursor, Antigravity, the stdio MCP launcher | Not available; they say so |
| OCR of scanned PDFs, printing through the system dialog | Not available; export to PDF and share it instead |
| Keys and passwords | An encrypted file whose key is in the Android Keystore |

The engine's data lives in the app's private storage, in a folder named FormTxt with the same subfolders as on a computer.

## The contract

1. `Termux.kt` and `EngineProvider.kt` are the suite's shared files; copy new versions in with only the package line changed.
2. Nothing leaves the app without the person choosing the place through `ACTION_CREATE_DOCUMENT`, or a share they start.
3. FormSlot stays a separate program, never linked; the APK's notices carry its GPL-3.0 line.

## Gotchas

- v0.41.0's Android build stopped on a PDF library that needs a newer picture library than Android has; v0.41.1 uses the previous release on Android.
- The Python runtime download can be turned away by a busy server; the build tries a second copy and checks the file.
- An Android System WebView too old for start-of-document scripts gets a message asking to update it.

## Related

[[Releasing]] · [[Agents-and-MCP]] · [[Manual-Android]]

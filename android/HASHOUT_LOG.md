# android HASHOUT_LOG

Living log for the Android shell, v0.41.0. The Kotlin carries no comments; the reasons live here, anchored by file and symbol.

## Org navi map

```
settings.gradle.kts, build.gradle.kts   one app module; AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0, Gradle 8.14.3
app/build.gradle.kts                    version from src-tauri/tauri.conf.json or -PformtxtVersion, arm64-v8a, minSdk 34, signing, chaquopy block
app/src/main/AndroidManifest.xml        one activity, the text document VIEW and SEND filters, FileProvider, EngineProvider, loopback-only cleartext
app/src/main/java/ai/nodemode/formtxt/  FormtxtApp (owns Engine), Engine, MainActivity (WebView, bridge), Files, SecretKey, Termux and EngineProvider (shared)
staged/                                 written by setup/build_android, never committed: python sources, formtxt_res, wheels, jniLibs, venv, site
```

## 1. FormPDF's shell, renamed · v0.41.0, logged 2026-12-15 EST (the whole folder)

kind: feat · sprint contract C5, Android group A

The folder is FormPDF 0.73.0's `android/` with its names, its engine entry (`formtxt_android`) and its file types changed, as the contract asks. The reasons for the frame (Chaquopy instead of Tauri mobile, the engine once per process on the `Application`, the window key given only to the engine's origin with a document-start script, no reload on configuration changes, insets on the root view) are FormPDF's and hold here unchanged; see FormPDF's `android/HASHOUT_LOG.md` sections 1 to 4. `Engine.whenReady` passes `applicationInfo.nativeLibraryDir`, so the engine finds `libformslot.so`.

## 2. Files in: VIEW, SEND and shared text · v0.41.0 (AndroidManifest intent filters; MainActivity.take, hand; Files.bringIn, bringInText)

FormTxt opens `.ftxt` (`application/x-formtxt`, from `docs/FORMAT.md`), Word, OpenDocument text, RTF, Markdown, HTML and plain text, so those types are in both the VIEW and the SEND filters; a second VIEW filter matches the extensions for providers that send `application/octet-stream`. The file is copied into `files/FormTxt/Inbox` with a safe name that keeps an extension FormTxt reads (or gets one from the MIME type), and its path goes to the window as `window.__formtxtOpen([path])`, retried for 30 s while the window loads. The window asks the engine's `POST /api/documents/import-inbox`, which reads only files inside that Inbox and deletes the copy after the import. A SEND with only text (`EXTRA_TEXT`) becomes `Shared text.txt` (or the subject), so sharing a note from another app starts a document.

## 3. Files out: the save sheet and share · v0.41.0 (MainActivity.Bridge.save, share, decoded; Files.export)

The window's downloads are blob links clicked from script, which an Android WebView ignores. The window sends the bytes as base64 with a name and a type (`FormtxtAndroid.save` or `.share`); the shell writes them to `files/FormTxt/Exports` on its I/O thread, then opens `ACTION_CREATE_DOCUMENT` (the copy is deleted after the person picks a place or cancels) or a share sheet through the FileProvider. Every bridge call first checks that the WebView is still on the engine's origin.

## 4. The secrets key lives in the Android Keystore · v0.41.0 (SecretKey.dataKey; Engine.whenReady)

Android has no keychain the engine's keyring can use, and the family rule is no memory-only key store, so provider keys and passwords go to the engine's encrypted secrets file. Its 32-byte data key is made once, wrapped with an AES-256-GCM key that stays inside the Android Keystore, and kept in `noBackupFilesDir` (never in a backup). `Engine` unwraps it and passes it to `formtxt_android.start` as an argument, not through the environment.

## 5. Termux and the engine provider · v0.41.0 (Termux.kt, EngineProvider.kt; MainActivity.Bridge.termux*)

Both files are the family's shared copies (the reference every Form app copies), unchanged except the package line (C5 decision 2, C9 revised). `Termux.probe` calls back on the main thread, so the bridge hands its JSON (`State.json()`) straight to the window. The manifest declares no permission of its own: the provider is exported and answers only callers with the same signature, `Engine` publishes the address, key and `/mcp` once the engine serves and calls `EngineProvider.clear()` when the start fails and when the engine's thread ends.
